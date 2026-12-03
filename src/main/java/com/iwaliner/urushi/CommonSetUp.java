package com.iwaliner.urushi;

import com.iwaliner.urushi.network.NetworkAccess;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;


@Mod.EventBusSubscriber(modid = ModCoreUrushi.ModID, bus = Mod.EventBusSubscriber.Bus.MOD)
public class CommonSetUp {

    @SubscribeEvent
    public static void CommonSetUpEvent(FMLCommonSetupEvent event) {
        NetworkAccess.register();
    }


}
