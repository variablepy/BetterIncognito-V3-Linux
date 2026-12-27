import hashlib
import os
import re
import subprocess
import tempfile
import threading

from ..update import paths

sizethreshold = 512
padguard = "__bi_bytecode_pad_guard"

marker = bytes.fromhex("527a104a5b3209e0")
error = ""
_state = threading.local()


def seterror(message, wrapped=False, source=None):
    global error
    error = message
    _state.error = message
    _state.wrapped = wrapped
    _state.source = source

def compilerpath():
    override = os.environ.get("BI_LUAU_COMPILE", "")
    if override:
        return override
    try:
        from ..update import downloads
        return downloads.ensure_luau_compiler()
    except Exception:
        return paths.compilepath()

def padprefix(count):
    lines = ["if " + padguard + " then"]
    for index in range(count):
        token = ("BI_PAD_%02d_" % index) + ("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" * 3)
        lines.append('  local __bi_pad_%d = "%s"' % (index, token))
        lines.append("  print(__bi_pad_%d)" % index)
    lines.append("end")
    return "\n".join(lines) + "\n"

def runcompiler(payload, debuglevel, optimizationlevel):
    global error
    compiler = compilerpath()
    if os.path.isfile(compiler) and not os.access(compiler, os.X_OK):
        try:
            os.chmod(compiler, 0o755)
        except OSError:
            pass
    if not (os.path.isfile(compiler) and os.access(compiler, os.X_OK)):
        try:
            from ..update import downloads
            detail = getattr(downloads, "last_error", "")
        except Exception:
            detail = ""
        if detail:
            seterror("luau compiler unavailable: " + detail)
        else:
            seterror("luau compiler is missing at " + compiler)
        return b""
    handle = tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8")
    path = handle.name
    try:
        handle.write(payload)
        handle.close()
        result = subprocess.run(
            [
                compiler,
                "--binary",
                "--fflags=LuauExperimentalIfLocalSyntax=true,LuauExperimentalWhileLocalSyntax=true",
                "-O%d" % optimizationlevel,
                "-g%d" % debuglevel,
                path,
            ],
            capture_output=True,
        )
    except OSError as problem:
        seterror(str(problem))
        return b""
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass
    if result.returncode != 0 or not result.stdout:
        seterror(result.stderr.decode("utf-8", "replace").strip() or "luau compilation failed")
        return b""
    seterror("")
    return result.stdout

def compile(source, debuglevel=0, optimizationlevel=1):
    global error
    payload = source if isinstance(source, str) else bytes(source).decode("utf-8", "replace")
    if payload.startswith("\ufeff"):
        payload = payload[1:]
    raw = runcompiler(payload, debuglevel, optimizationlevel)
    if not raw:
        return b""
    if len(raw) >= sizethreshold:
        return raw
    for count in range(4, 40, 2):
        padded = padprefix(count) + payload
        attempt = runcompiler(padded, debuglevel, optimizationlevel)
        if attempt and len(attempt) >= sizethreshold:
            return attempt
    seterror("could not pad bytecode above size threshold")
    return b""

def wrapheader(source):
    source = source.removeprefix("\ufeff")
    lines = source.splitlines(keepends=True)
    header = []
    index = 0
    for line in lines:
        stripped = line.lstrip()
        if stripped.strip() and not stripped.startswith("--!"):
            break
        header.append(line)
        index += 1
    return header, lines[index:]


def wrapsource(source):
    header, body = wrapheader(source)
    prefix = "".join(header)
    if prefix and not prefix.endswith(("\n", "\r")):
        prefix += "\n"
    return prefix + "return function(...)\n" + "".join(body) + "\nend"


def compilewrapped(source, debuglevel=0, optimizationlevel=1):
    raw = compile(wrapsource(source), debuglevel, optimizationlevel)
    if raw:
        return raw
    wrappererror = lasterror()
    fallback = compile(source, debuglevel, optimizationlevel)
    if not fallback:
        return b""
    seterror(wrappererror, True, source)
    return b""


def formaterror(chunkname="", fallback=""):
    source = getattr(_state, "source", None) if getattr(_state, "wrapped", False) else None
    return formatdiagnostic(lasterror(), chunkname, fallback, source)


def formatdiagnostic(message, chunkname="", fallback="", source=None):
    text = (message or "").replace("\x00", "").strip()
    if not text:
        text = "luau compilation failed"
    name = chunkname[1:] if chunkname.startswith("=") else chunkname
    if not name:
        name = fallback or ""
    match = None
    detail = None
    line = None
    lua_match = re.match(r"^(?:.*?)\((\d+),(\d+)\):\s*(.*)$", text, re.S)
    win_match = re.match(r"^:(\d+):\s*(.*)$", text, re.S)
    if lua_match:
        line = int(lua_match.group(1))
        detail = lua_match.group(3).strip()
    elif win_match:
        line = int(win_match.group(1))
        detail = win_match.group(2).strip()
    if line is not None:
        if source is not None:
            header, _ = wrapheader(source)
            if line > len(header):
                line -= 1
        if line < 1:
            line = 1
        if name:
            return f"{name}:{line}: {detail}"
        return f"{line}: {detail}"
    if name and not re.match(r"^[^:\s]+:\d+:", text):
        return f"{name}: {text}"
    return text

def sign(bytecodeblob):
    if not bytecodeblob:
        return b""
    seed = hashlib.blake2b(bytes(bytecodeblob), digest_size=16).digest()
    head = seed[:4]
    middle = seed[4:16]
    left = bytes(a ^ b for a, b in zip(head, bytes.fromhex("70181774")))
    right = bytes(a ^ b for a, b in zip(head, bytes.fromhex("32c46a01")))
    error = ""
    return bytes(bytecodeblob) + head + middle + left + right

def buildblob(bytecodeblob):
    from . import opcode

    encoded, count, chunks = opcode.encodemodule(bytecodeblob)
    signed = sign(encoded)
    if not signed:
        return b""
    return marker + signed

def lasterror():
    return getattr(_state, "error", "") or error or "luau compilation failed"

def verify_bytecode(raw):
    if not raw:
        return (False, lasterror())
    if raw[0] != 0x0E:
        return (False, "unexpected bytecode version")
    from . import opcode

    try:
        regions, version, typesversion = opcode.findcoderegions(raw)
    except ValueError as problem:
        return (False, str(problem))
    for codeoffset, sizecode in regions:
        sequence = opcode.walk(raw, codeoffset, sizecode, encoded=False)
        if not sequence:
            return (False, "empty function")
        if sequence[-1][0] + opcode.oplength(sequence[-1][2]) * 4 != codeoffset + sizecode * 4:
            return (False, "desynchronised walk")
        if sequence[-1][2] != 22:
            return (False, "function does not end in return")
    return (True, "")


def verify(source):
    return verify_bytecode(compile(source))
