package com.dimonza.kobolds.block;

import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.ShapeContext;
import net.minecraft.item.ItemPlacementContext;
import net.minecraft.state.StateManager;
import net.minecraft.state.property.DirectionProperty;
import net.minecraft.state.property.EnumProperty;
import net.minecraft.state.property.Properties;
import net.minecraft.util.BlockMirror;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.shape.VoxelShape;
import net.minecraft.world.BlockView;

/** The round window of a burrow: a thin wall with a ring in it, on the outer side of its block. */
public class RoundBlock extends Block {
    public static final DirectionProperty FACING = Properties.HORIZONTAL_FACING;
    public static final EnumProperty<RoundColor> COLOR = EnumProperty.of("color", RoundColor.class);

    public RoundBlock(Settings settings) {
        super(settings);
        setDefaultState(getStateManager().getDefaultState().with(FACING, Direction.SOUTH).with(COLOR, RoundColor.GREEN));
    }

    /** a slab of the given height and thickness along the side the block faces */
    protected static VoxelShape side(Direction facing, double height, double thickness) {
        return switch (facing) {
            case NORTH -> Block.createCuboidShape(0, 0, 0, 16, height, thickness);
            case WEST -> Block.createCuboidShape(0, 0, 0, thickness, height, 16);
            case EAST -> Block.createCuboidShape(16 - thickness, 0, 0, 16, height, 16);
            default -> Block.createCuboidShape(0, 0, 16 - thickness, 16, height, 16);
        };
    }

    @Override
    public VoxelShape getOutlineShape(BlockState state, BlockView world, BlockPos pos, ShapeContext context) {
        return side(state.get(FACING), 16, 3);
    }

    @Override
    public BlockState getPlacementState(ItemPlacementContext context) {
        return getDefaultState().with(FACING, context.getHorizontalPlayerFacing().getOpposite());
    }

    @Override
    public BlockState rotate(BlockState state, BlockRotation rotation) {
        return state.with(FACING, rotation.rotate(state.get(FACING)));
    }

    @Override
    public BlockState mirror(BlockState state, BlockMirror mirror) {
        return state.rotate(mirror.getRotation(state.get(FACING)));
    }

    @Override
    protected void appendProperties(StateManager.Builder<Block, BlockState> builder) {
        builder.add(FACING, COLOR);
    }
}
