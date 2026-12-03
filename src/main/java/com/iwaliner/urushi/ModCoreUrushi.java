package com.iwaliner.urushi;

import com.iwaliner.urushi.block.*;

import com.iwaliner.urushi.network.FramedBlockTextureConnectionData;
import com.iwaliner.urushi.network.FramedBlockTextureConnectionProvider;
import com.iwaliner.urushi.util.UrushiUtils;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.*;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.capabilities.RegisterCapabilitiesEvent;
import net.minecraftforge.event.AttachCapabilitiesEvent;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.event.entity.player.*;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.RegistryObject;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

import java.util.*;

@Mod("urushi")
public class ModCoreUrushi {
    public static final String ModID = "urushi";

    public static List<RegistryObject<Item>> urushiTabContents=new ArrayList<>();
    public static List<RegistryObject<Item>> urushiPlasterTabContents=new ArrayList<>();
    public static List<RegistryObject<Item>> urushiWoodTabContents=new ArrayList<>();

    public static Logger logger = LogManager.getLogger("urushi");
    public static IEventBus modEventBus;

    public ModCoreUrushi() {
        modEventBus = FMLJavaModLoadingContext.get().getModEventBus();
        /**コンフィグを登録*/
        ModLoadingContext.get().registerConfig(ModConfig.Type.COMMON,ConfigUrushi.spec,"urushi.toml");

        /**アイテムとブロックを登録*/
        ItemAndBlockRegister.register(modEventBus);

        /**ブロックエンティティ(旧タイルエンティティ)を登録*/
        BlockEntityRegister.register(modEventBus);

        /**エンティティを登録*/
        EntityRegister.register(modEventBus);

        /**流体を登録*/
        FluidRegister.register(modEventBus);
        FluidTypeRegister.register(modEventBus);

        /**メニュー(旧コンテナ)を登録*/
        MenuRegister.register(modEventBus);

        /**パーティクルを登録*/
       ParticleRegister.register(modEventBus);

        /**サウンドを登録*/
        SoundRegister.register(modEventBus);

        modEventBus.addListener(this::CreativeTabEvent);
        MinecraftForge.EVENT_BUS.register(this);

    }
    @SubscribeEvent
    public void CreativeTabEvent(BuildCreativeModeTabContentsEvent event)
    {
        if (event.getTabKey() == CreativeModeTabs.REDSTONE_BLOCKS) {
            event.accept(ItemAndBlockRegister.invisible_button_item.get());
            event.accept(ItemAndBlockRegister.invisible_lever_item.get());
            event.accept(ItemAndBlockRegister.invisible_pressure_plate_item.get());
            event.accept(ItemAndBlockRegister.ghost_dirt.get());
            event.accept(ItemAndBlockRegister.ghost_stone.get());
            event.accept(ItemAndBlockRegister.ghost_concrete.get());
            event.accept(ItemAndBlockRegister.ghost_plaster.get());
            event.accept(ItemAndBlockRegister.ghost_wattle_and_daub.get());
            event.accept(ItemAndBlockRegister.ghost_sand_coast.get());
            event.accept(ItemAndBlockRegister.wooden_cabinetry_slab.get());
            event.accept(ItemAndBlockRegister.wooden_cabinetry.get());
            event.accept(ItemAndBlockRegister.doubled_wooden_cabinetry.get());
        }
    }

    /**アイテムに説明書きを追加*/
    @SubscribeEvent
    public void ItemTooltipEvent(ItemTooltipEvent event) {

        Item item = event.getItemStack().getItem();
        Block block = Block.byItem(item);
        List<Component> tooltipList = event.getToolTip();

        if(block instanceof Roof225Block&&event.getEntity()!=null){
            UrushiUtils.setBlinkingInfoWithColor(tooltipList,"roof_225", Objects.requireNonNull(event.getEntity()).level(),ChatFormatting.GRAY,ChatFormatting.YELLOW);
        }else if(block instanceof Roof45Block&&event.getEntity()!=null){
            UrushiUtils.setBlinkingInfoWithColor(tooltipList,"roof_45", Objects.requireNonNull(event.getEntity()).level(),ChatFormatting.GRAY,ChatFormatting.YELLOW);
        }else if(block instanceof ParapetBlock&&event.getEntity()!=null){
            UrushiUtils.setBlinkingInfoWithColor(tooltipList,"parapet", Objects.requireNonNull(event.getEntity()).level(),ChatFormatting.GRAY,ChatFormatting.YELLOW);
        }else if(block instanceof BarsBlock&&event.getEntity()!=null){
            UrushiUtils.setBlinkingInfoWithColor(tooltipList,"bars", Objects.requireNonNull(event.getEntity()).level(),ChatFormatting.GRAY,ChatFormatting.YELLOW);
        }else if(block instanceof KakejikuBlock&&event.getEntity()!=null){
            UrushiUtils.setBlinkingInfoWithColor(tooltipList,"kakejiku", Objects.requireNonNull(event.getEntity()).level(),ChatFormatting.GRAY,ChatFormatting.YELLOW);
        }else if(block instanceof AbstractFramedBlock||block instanceof FramedPaneBlock&&event.getEntity()!=null){
            ChatFormatting color=ChatFormatting.GRAY;
            if(event.getEntity()!=null&&event.getEntity().level().getGameTime() % 20>=10){
                color=ChatFormatting.YELLOW;
            }
            tooltipList.add((Component.translatable("info.urushi.framed_block1" )).withStyle(color));
            String keyString= ClientSetUp. connectionKey.getKey().getName();
            String begin=".";
            int beginIndex = keyString.indexOf(begin);
            String preExtractedKey = keyString.substring(beginIndex+1);
            int beginIndex2 = preExtractedKey.indexOf(begin);
            String extractedKey = preExtractedKey.substring(beginIndex2+1);
            tooltipList.add((Component.translatable("info.urushi.framed_block2")
                    .append(" '"+extractedKey+"' ").append(Component.translatable("info.urushi.framed_block3")))
                    .withStyle(color));
        }
        if(item==Item.byBlock(ItemAndBlockRegister.cypress_sapling.get())){
            UrushiUtils.setInfo(tooltipList,"cypress_sapling");
        }else if(item==Item.byBlock(ItemAndBlockRegister.japanese_cedar_sapling.get())){
            UrushiUtils.setInfo(tooltipList,"japanese_cedar_sapling");
        }else if(item==Item.byBlock(ItemAndBlockRegister.lacquer_sapling.get())){
            UrushiUtils.setInfo(tooltipList,"lacquer_sapling");
        }
    }

    @SubscribeEvent
    public void AttachCapabilitiesPlayer(AttachCapabilitiesEvent<Entity> event) {
        if(event.getObject() instanceof Player) {
            if(!event.getObject().getCapability(FramedBlockTextureConnectionProvider.FRAMED_BLOCK_TEXTURE_CONNECTION).isPresent()) {
                event.addCapability(new ResourceLocation(ModID, "framed_blocks_texture_connection"), new FramedBlockTextureConnectionProvider());
            }
        }
    }

    @SubscribeEvent
    public void RegisterCapabilities(RegisterCapabilitiesEvent event) {
        event.register(FramedBlockTextureConnectionData.class);
    }
}
