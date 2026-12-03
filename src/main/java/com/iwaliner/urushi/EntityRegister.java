package com.iwaliner.urushi;

import com.iwaliner.urushi.entiity.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public class EntityRegister {
    public static final DeferredRegister<EntityType<?>> Entities = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, ModCoreUrushi.ModID);
    public static final RegistryObject<EntityType<CushionEntity>> Cushion=Entities.register("cushion", () -> EntityType.Builder.<CushionEntity>of(CushionEntity::new, MobCategory.MISC).sized(1.15F, 0.5F).clientTrackingRange(8).build(new ResourceLocation(ModCoreUrushi.ModID,"cushion").toString()));

    public static void register(IEventBus eventBus) {
        Entities.register(eventBus);
    }

}
