# -*- coding: utf-8 -*-
from mod.common.mod import Mod
import mod.server.extraServerApi as serverApi


@Mod.Binding(name="emomcemcblmDoor", version="0.0.1")
class EmomcemcblmDoorMod(object):
    def __init__(self):
        pass

    @Mod.InitServer()
    def init_server(self):
        serverApi.RegisterSystem(
            "emomcemcblmDoor",
            "DoorServer",
            "emomcemcblmDoorScripts.doorServer.DoorServer")

    @Mod.DestroyServer()
    def destroy_server(self):
        pass

    @Mod.InitClient()
    def init_client(self):
        pass

    @Mod.DestroyClient()
    def destroy_client(self):
        pass
