# latest roblox offsets
# offsets were dumped by @faded.cold 

class Offsets:
    ClientVersion = "2.750.0.2046"

    class FakeDataModel:
        Pointer = 0x77698C8
        RealDataModel = 0x1F8

    class Instance:
        This = 0x8
        NameContainer = 0x68
        Name = 0x0
        ChildrenStart = 0x98
        ChildrenEnd = 0x8
        ChildrenCapacity = 0xA8
        ChildrenStride = 0x10
        ChildrenField = 0x70
        Parent = 0x60
        ClassDescriptor = 0x18
        ClassName = 0x8
        ClassBase = 0x1B8
        Primitive = 0x168
        PrimitiveWorld = 0x200
        TouchHandler = 0x138
        ReportTouch = 0x62AEC0E

    class Players:
        LocalPlayer = 0x108

    class Player:
        UserId = 0xB8
        DisplayName = 0x108
        ModelInstance = 0x288
        Mouse = 0x1250

    class Humanoid:
        Health = 0x174
        MaxHealth = 0x190
        WalkSpeed = 0x1B8
        WalkSpeedCheck = 0x38C
        JumpPower = 0x18C
        JumpHeight = 0x188
        HipHeight = 0x178
        MaxSlopeAngle = 0x194
        HealthDisplayDistance = 0x16C
        NameDisplayDistance = 0x198

    class DataModel:
        PlaceId = 0x190
        GameId = 0x188
        CreatorId = 0x180
        PlaceVersion = 0x1AC
        Workspace = 0x150

    class Workspace:
        CurrentCamera = 0x468
        Gravity = 0x988
        DistributedGameTime = 0x488

    class Camera:
        CameraSubject = 0xA8
        CFrame = 0xB8
        Position = 0xDC
        FieldOfView = 0x120

    class Model:
        PrimaryPart = 0x218

    class BasePart:
        Primitive = 0x168

    class Primitive:
        Rotation = 0xB0
        Position = 0xD4
        Size = 0x1C4
        AssemblyLinearVelocity = 0xE0
        AssemblyAngularVelocity = 0xEC

    class Misc:
        Value = 0xA0
        StringLength = 0x8
        StringPointer = 0x10

    class ModuleScript:
        Container = 0x110
        ByteCode = 0x110
        State = 0x128
        Flag = 0x120
        ModuleVmStates = 0x120
        Others = 0x150
        MenuIsOpen = 0x135
        ContainerDigest = 0x0
        ContainerSize = 0x18
        ContainerLength = 0x20
        ContainerBuffer = 0x28
        ContainerId = 0x30

    class LocalScript:
        ByteCode = 0x110
        AltByteCode = 0x120

    class ByteCode:
        Digest = 0x0
        Buffer = 0x28
        Length = 0x20
        Capacity = 0x18
        Size = 0x50

    class Input:
        Trigger = 0x8

    class ScriptContext:
        RequireBypass = 0xB60

    class ClickDetector:
        FireMouseClick = 0x56F197C
        FireRightMouseClick = 0x56F1B0C
        FireMouseHoverEnter = 0x56F2C80
        FireMouseHoverLeave = 0x56F26F6

    class ProximityPrompt:
        Fire = 0x4EE975A

    class Lua:
        LuaVM_Load = 0x245547A
        auxsort = 0x24FD8C3
        buffer_read = 0x46736FE
        luaB_print = 0x466C5E2
        luaB_next = 0x24FBE48
        luaB_type = 0x466CBB5
        luaB_tostring = 0x466CB87
        luaB_tonumber = 0x466CA32
        luaB_unpack = 0x466DA85
        luaD_growstack = 0x24C3515
        luaD_pcall = 0x24566CD
        luaD_precall = 0x245B8E1
        luaD_rawrunprotected = 0x236391A
        luaH_getstr = 0x236BFF2
        luaH_new = 0x2363A87
        luaH_set = 0x2364C25
        luaM_toobig = 0x35305AC
        luaU_Deserialize = 0x3533B20
        lua_newthread = 0x2452F1C
        lua_next = 0x24CA28D
        lua_resume = 0x245B857
        pseudo2addr = 0x35301D0
        str_find = 0x466F3CE
        str_format = 0x466F3D8

    class LuaState:
        Status = 0x3
        IsActive = 0x5
        Global = 0x18
        Userdata = 0x60
        Base = 0x20
        StackLast = 0x28
        CallInfoPtr = 0x30
        Top = 0x38
        Stack = 0x40
        BaseCi = 0x50
        GlobalsTable = 0x68
        Ci = 0x30
        EndCi = 0x48
        GcList = 0x10
        OpenUpval = 0x70
        StackSize = 0x80
        SizeCI = 0x84

    class GlobalState:
        Mt = 0x440
        GcThreshold = 0x30
        TotalBytes = 0x38
        MainThread = 0xA8
        GcDisabled = 0x28
        GcState = 0x29
        CurrentWhite = 0x2A
        Registry = 0x620
        GcoPageArray = 0x1F0
        GcoPageClasses = 40
        Gray = 0x10
        Weak = 0x18
        GrayAgain = 0x20

    class GCObject:
        MemCat = 0x0
        Type = 0x1
        Marked = 0x2

    class LuaObject:
        Marked = 0x2

    class LuaPage:
        ListPrev = 0x0
        ListNext = 0x8
        Prev = 0x10
        Next = 0x18
        PageSize = 0x20
        BlockSize = 0x24
        FreeList = 0x28
        FreeNext = 0x30
        BusyBlocks = 0x34
        Flags = 0x38
        Data = 0x40

    class LuaTable:
        SizeArray = 0x8
        Node = 0x10
        Array = 0x18
        Gclist = 0x20
        Metatable = 0x28
        GcList = 0x20
        Size = 0x30

    class Udata:
        Length = 0x4
        Metatable = 0x8
        Data = 0x10

    class RobloxExtraSpace:
        Script = 0x68

    class ObjectValue:
        Value = 0xA0

    class CallInfo:
        Base = 0x0
        Proto = 0x8
        Function = 0x10
        Top = 0x18
        SavedPc = 0x20
        NResults = 0x28
        Flags = 0x2C
        Size = 0x30
        Func = 0x10

    class TValue:
        Value = 0x0
        Extra = 0x8
        Tag = 0xC
        Size = 0x10
        Type = 0xC
        TagNil = 0x0
        TagBoolean = 0x1
        TagLightUserdata = 0x2
        TagNumber = 0x3
        TagVector = 0x4
        TagString = 0x5
        TagTable = 0x6
        TagFunction = 0x7
        TagUserdata = 0x8
        TagThread = 0x9
        TagBuffer = 0xA
        TagClass = 0xB

    class Closure:
        IsC = 0x3
        StackSize = 0x4
        Env = 0x10
        LuaProto = 0x18
        CFunction = 0x28
        NuPvalues = 0x5
        Preload = 0x6
        GcList = 0x8
        Proto = 0x18
        UpRefs = 0x20
        DebugName = 0x18
        Cont = 0x20
        CUpvalues = 0x30

    class Proto:
        IsVararg = 0x5
        MaxStackSize = 0x3
        Nups = 0x6
        Flags = 0x7
        NumParams = 0x4
        Children = 0x90
        LineInfo = 0x10
        GcList = 0x88
        DebugName = 0x48
        Constants = 0x60
        Code = 0x68
        Source = 0x8
        LineDefined = 0xB0
        SizeK = 0xA8
        SizeCode = 0xB4
        SizeChildren = 0x9C
        SizeUpvalues = 0xA0
        SizeLineInfo = 0xAC
        AbsLineInfo = 0x70
        Upvalues = 0x78
        CodeEntry = 0x80
        Execcount = 0x20
        UserData = 0x28
        Size = 0xF0

    class UpVal:
        Value = 0x8
        OwnValue = 0x10
        Size = 0x28

    class TString:
        Length = 0x14
        Data = 0x18

    class TaskScheduler:
        Pointer = 0x7ABF738
        MaxFPS = 0xB8

    class RakNet:
        TransportSend = 0x55BE12E
        ConnectionSend = 0x6427B06
        PeerSend = 0x443C752
        ClientReceive = 0x63F0E14
        BitStreamVtable = 0x7020628
        NetworkStreamVtable = 0x6F0AC08
        TransportVtable = 0x71251C0
        PeerVtable = 0x701F080
        ReceiveVtable = 0x73129E8
        BitStreamBits = 0xC
        BitStreamData = 0x18
        BitStreamSize = 0x20
        SendVtableSlot = 7
        PeerVtableSlot = 29
        ReceiveVtableSlot = 0x18
        ConnectionReceiveSlot = 0xB8
        ReplicatorReceiveSlot = 0x2C0
        ClientVtable = 0x73126F8
        ReplicatorVtable = 0x7311588
        ClientReplicator = 0xEE8
        ClientReplicatorAlt = 0xEF0
        ReplicatorConnection = 0x108
        RecvDispatch = 0x6401BF2

clientversion = Offsets.ClientVersion

class offsets:
    def __init__(self, table=None):
        self.table = table if isinstance(table, dict) else buildtable()

    def get(self, path, default=0):
        slot = self.table
        for part in path.split("."):
            if not isinstance(slot, dict) or part not in slot:
                return default
            slot = slot[part]
        if isinstance(slot, bool) or not isinstance(slot, int):
            return default
        return slot

    @property
    def clientversion(self):
        return self.table.get("clientversion", "")

def buildtable():
    table = {"clientversion": Offsets.ClientVersion}
    for name, value in vars(Offsets).items():
        if name.startswith("__") or name == "ClientVersion":
            continue
        if not isinstance(value, type):
            continue
        group = {}
        for field, number in vars(value).items():
            if field.startswith("__") or isinstance(number, type):
                continue
            if isinstance(number, bool) or not isinstance(number, int):
                continue
            group[field] = number
        if group:
            table[name] = group
    return table

state = {}

def getoffsets():
    cached = state.get("current")
    if cached is None:
        cached = offsets(buildtable())
        state["current"] = cached
    return cached
