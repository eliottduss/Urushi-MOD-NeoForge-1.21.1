package com.iwaliner.urushi;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.common.MinecraftForge;

import java.util.*;

public class TagUrushi {


    public static final TagKey<Block> QUARTZ_CLUSTER_PLACEABLE =TagKey.create(Registries.BLOCK, new ResourceLocation(ModCoreUrushi.ModID,"quartz_cluster_placeable"));
    public static final TagKey<Block> GRASS_BLOCK_WITH_FALLEN_LEAVES_INGREDIENT =TagKey.create(Registries.BLOCK, new ResourceLocation(ModCoreUrushi.ModID,"grass_block_with_fallen_leaves_ingredient"));
    public static final TagKey<Block> JAPANESE_TIMBER_BAMBOO_PLACEABLE =TagKey.create(Registries.BLOCK, new ResourceLocation(ModCoreUrushi.ModID,"japanese_timber_bamboo_placeable"));
}
