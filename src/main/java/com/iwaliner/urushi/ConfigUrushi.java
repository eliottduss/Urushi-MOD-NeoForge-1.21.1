package com.iwaliner.urushi;

import net.minecraftforge.common.ForgeConfigSpec;

public final class ConfigUrushi {
    public static final ForgeConfigSpec.Builder builder=new ForgeConfigSpec.Builder();
    public static final ForgeConfigSpec spec;
    public static final ForgeConfigSpec.ConfigValue<Integer> maxHightBamboo;
    public static final ForgeConfigSpec.ConfigValue<Integer> fallingLeafParticleAmount;
    public static final ForgeConfigSpec.ConfigValue<Integer> fallingSakuraParticleAmount;
    public static final ForgeConfigSpec.ConfigValue<Boolean> WindBellSound;
    public static final ForgeConfigSpec.ConfigValue<Boolean> instantlySlidingDoor;

    static {
        builder.push("block settings");
        maxHightBamboo=builder.comment("max height of Japanese Timber Bamboo").define("max height(1～2147483647)",10);
        instantlySlidingDoor=builder.comment("open and close Shojis, Fusumas, and Glass Sliding Door instantly").define("instantry open and close sliding doors(true/false)",false);
        WindBellSound=builder.comment("Play the sound of Wind Bell").define("play wind bell sound(true/false)",true);
        builder.pop();
        builder.push("particle settings");
        fallingLeafParticleAmount=builder.comment("amount of falling leaf particles").define("falling leaf(1～100)",50);
        fallingSakuraParticleAmount=builder.comment("amount of falling sakura particles").define("falling sakura(1～100)",60);
        builder.pop();
        spec=builder.build();
    }
}
