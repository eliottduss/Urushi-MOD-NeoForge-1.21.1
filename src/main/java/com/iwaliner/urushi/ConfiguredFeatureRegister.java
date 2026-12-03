package com.iwaliner.urushi;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;

/** Arbres que font pousser les pousses du mod. Leur forme est décrite dans data/urushi/worldgen/configured_feature. */
public class ConfiguredFeatureRegister {

    public static ResourceKey<ConfiguredFeature<?, ?>> registerKey(String name) {
        return ResourceKey.create(Registries.CONFIGURED_FEATURE, new ResourceLocation(ModCoreUrushi.ModID, name));
    }

    public static final ResourceKey<ConfiguredFeature<?, ?>> APRICOT_KEY = registerKey("japanese_apricot");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GLOWING_APRICOT_KEY = registerKey("glowing_japanese_apricot");
    public static final ResourceKey<ConfiguredFeature<?, ?>> SAKURA_KEY = registerKey("sakura");
    public static final ResourceKey<ConfiguredFeature<?, ?>> FANCY_SAKURA_KEY = registerKey("fancy_sakura");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GLOWING_SAKURA_KEY = registerKey("glowing_sakura");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GLOWING_FANCY_SAKURA_KEY = registerKey("glowing_fancy_sakura");
    public static final ResourceKey<ConfiguredFeature<?, ?>> RED_KEY = registerKey("red");
    public static final ResourceKey<ConfiguredFeature<?, ?>> ORANGE_KEY = registerKey("orange");
    public static final ResourceKey<ConfiguredFeature<?, ?>> YELLOW_KEY = registerKey("yellow");
    public static final ResourceKey<ConfiguredFeature<?, ?>> LACQUER_KEY = registerKey("lacquer");
    public static final ResourceKey<ConfiguredFeature<?, ?>> CYPRESS_KEY = registerKey("cypress");
    public static final ResourceKey<ConfiguredFeature<?, ?>> MEGA_CYPRESS_KEY = registerKey("mega_cypress");
    public static final ResourceKey<ConfiguredFeature<?, ?>> CEDAR_KEY = registerKey("japanese_cedar");
    public static final ResourceKey<ConfiguredFeature<?, ?>> MEGA_CEDAR_KEY = registerKey("mega_japanese_cedar");
    public static final ResourceKey<ConfiguredFeature<?, ?>> MANDARIN_KEY = registerKey("mandarin");
}
