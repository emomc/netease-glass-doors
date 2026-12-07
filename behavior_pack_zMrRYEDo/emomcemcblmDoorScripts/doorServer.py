# -*- coding: utf-8 -*-
import mod.server.extraServerApi as serverApi

NS = "emomcemcblm:"
UPPER = "_upper"
OPEN = NS + "open"
HALF = NS + "half"


class DoorServer(serverApi.GetServerSystemCls()):
    def __init__(self, namespace, name):
        super(DoorServer, self).__init__(namespace, name)
        self._level_id = serverApi.GetLevelId()
        self._factory = serverApi.GetEngineCompFactory()
        self._busy = set()
        ns = serverApi.GetEngineNamespace()
        sys_name = serverApi.GetEngineSystemName()
        self.ListenForEvent(ns, sys_name, "ServerBlockUseEvent", self, self._on_use)
        self.ListenForEvent(ns, sys_name, "EntityPlaceBlockAfterServerEvent", self, self._on_place)
        self.ListenForEvent(ns, sys_name, "DestroyBlockEvent", self, self._on_destroy)
        self._register_use_whitelist()

    def _register_use_whitelist(self):
        # Custom blocks do not fire ServerBlockUseEvent until they are on this list.
        comp = self._factory.CreateBlockUseEventWhiteList(self._level_id)
        comp.AddBlockItemListenForUseEvent(NS[:-1] + ":*")

    def Destroy(self):
        ns = serverApi.GetEngineNamespace()
        sys_name = serverApi.GetEngineSystemName()
        self.UnListenForEvent(ns, sys_name, "ServerBlockUseEvent", self, self._on_use)
        self.UnListenForEvent(ns, sys_name, "EntityPlaceBlockAfterServerEvent", self, self._on_place)
        self.UnListenForEvent(ns, sys_name, "DestroyBlockEvent", self, self._on_destroy)

    def _block_comp(self):
        return self._factory.CreateBlockInfo(self._level_id)

    def _state_comp(self):
        return self._factory.CreateBlockState(self._level_id)

    def _block_name(self, pos, dim):
        info = self._block_comp().GetBlockNew(pos, dim)
        if not info:
            return None
        return info.get("name")

    def _states(self, pos, dim):
        return self._state_comp().GetBlockStates(pos, dim) or {}

    def _set_states(self, pos, dim, states):
        self._state_comp().SetBlockStates(pos, states, dim)

    def _is_trapdoor_name(self, name):
        return name.endswith("glasstrapdoor")

    def _on_use(self, args):
        name = args.get("blockName")
        if not name or not name.startswith(NS):
            return
        dim = args.get("dimensionId", 0)
        pos = (args["x"], args["y"], args["z"])
        states = self._states(pos, dim)
        if OPEN not in states:
            return
        opened = int(states.get(OPEN) or 0) == 0
        states = dict(states)
        states[OPEN] = 1 if opened else 0
        self._set_states(pos, dim, states)
        args["cancel"] = True
        if HALF in states or name.endswith(UPPER):
            return
        above = (pos[0], pos[1] + 1, pos[2])
        if self._block_name(above, dim) != name + UPPER:
            return
        upper_states = dict(self._states(above, dim))
        if OPEN not in upper_states:
            return
        upper_states[OPEN] = 1 if opened else 0
        self._set_states(above, dim, upper_states)

    def _on_place(self, args):
        name = args.get("fullName")
        if not name or not name.startswith(NS) or name.endswith(UPPER):
            return
        dim = args.get("dimensionId", 0)
        x = args.get("x")
        y = args.get("y")
        z = args.get("z")
        if x is None:
            return
        pos = (x, y, z)
        if self._is_trapdoor_name(name):
            face = args.get("face")
            if face == 0:
                states = dict(self._states(pos, dim))
                states[HALF] = 1
                self._set_states(pos, dim, states)
            return
        above = (x, y + 1, z)
        above_name = self._block_name(above, dim)
        if above_name and above_name != "minecraft:air":
            return
        self._block_comp().SetBlockNew(
            above,
            {"name": name + UPPER, "aux": 0},
            0,
            dim,
            True)

    def _on_destroy(self, args):
        name = args.get("fullName")
        if not name or not name.startswith(NS) or name.endswith(UPPER):
            return
        if self._is_trapdoor_name(name):
            return
        dim = args.get("dimensionId", 0)
        x = args.get("x")
        y = args.get("y")
        z = args.get("z")
        if x is None:
            return
        key = (dim, x, y + 1, z)
        if key in self._busy:
            return
        self._busy.add(key)
        above = (x, y + 1, z)
        if self._block_name(above, dim) == name + UPPER:
            self._block_comp().SetBlockNew(above, {"name": "minecraft:air", "aux": 0}, 0, dim, True)
        self._busy.discard(key)
