package com.iwaliner.urushi.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FlowingFluid;
import net.minecraft.world.level.material.Fluids;

/**
 * Eau chaude de l'onsen : de l'eau qui fume. Pour Ukiyo elle ne soigne plus (l'original donnait Régénération II) :
 * l'onsen est un lieu de la zone jouable, et le soin reste l'affaire de l'hôpital et des composants médicaux.
 */
public class HotSpringWaterBlock extends LiquidBlock {

    public HotSpringWaterBlock(java.util.function.Supplier<? extends FlowingFluid> p_54694_, BlockBehaviour.Properties p_54695_) {
        super(p_54694_,p_54695_);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if(!level.getFluidState(pos.above()).is(Fluids.WATER)&&random.nextInt(40)==0) {
            double d0 = (double) pos.above().getX() + random.nextInt(10) * 0.1D;
            double d1 = (double) pos.above().getY() + random.nextInt(5) * 0.1D;
            double d2 = (double) pos.above().getZ() + random.nextInt(10) * 0.1D;
            level.addParticle(ParticleTypes.CLOUD, d0, d1, d2, 0.0D, 0.1D, 0.0D);
        }
    }
}
