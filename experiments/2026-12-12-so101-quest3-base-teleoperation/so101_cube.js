"use strict";

(() => {
    const cubeSize = 0.056;
    const halfSize = cubeSize / 2;
    const tabletop = 0.015;
    const tableRadius = 0.34;
    const gravity = 9.81;
    const restitution = 0.26;
    const states = new WeakMap();

    function box(types, size, color) {
        const { Mesh, BoxGeometry, Material } = types;
        return new Mesh(new BoxGeometry(...size), new Material({ color }));
    }

    function createState(root, tip, types, time) {
        const { Vector, Quaternion } = types;
        const table = box(types, [2 * tableRadius, 0.03, 2 * tableRadius], 0x426078);
        const cube = box(types, [cubeSize, cubeSize, cubeSize], 0xf6a623);
        // Dark inset makes wrist rotation and the cube's orientation visible.
        const marker = box(types, [0.031, 0.001, 0.031], 0x472908);
        marker.position.y = halfSize + 0.0005;
        cube.add(marker);
        const position = root.worldToLocal(tip.getWorldPosition(new Vector()));
        position.y = tabletop + halfSize;
        const distance = Math.hypot(position.x, position.z);
        if (distance < 0.08) {
            position.set(0.16, position.y, 0);
        } else {
            const scale = Math.min(0.22, Math.max(0.13, distance)) / distance;
            position.x *= scale;
            position.z *= scale;
        }
        cube.position.copy(position);
        root.add(table, cube);
        return {
            table, cube, time, held: false, triggerWasDown: false,
            velocity: new Vector(), previous: new Vector(), target: new Vector(),
            orientation: new Quaternion(), inverse: new Quaternion(),
            gripOffset: new Quaternion(), axes: new Vector(), upright: new Quaternion(),
        };
    }

    // One free cube. The table and ground provide vertical contact and friction.
    function stepFreeBody(state, dt) {
        const { cube, velocity, axes, upright } = state;
        const count = Math.max(1, Math.ceil(dt * 120));
        const step = dt / count;
        for (let index = 0; index < count; index += 1) {
            velocity.y -= gravity * step;
            cube.position.addScaledVector(velocity, step);
            // The projected half-height keeps a tilted cube above the support.
            axes.set(0, 1, 0).applyQuaternion(upright.copy(cube.quaternion).invert());
            const height = halfSize * (Math.abs(axes.x) + Math.abs(axes.y) + Math.abs(axes.z));
            const overTable = Math.max(Math.abs(cube.position.x), Math.abs(cube.position.z))
                <= tableRadius + halfSize;
            const onTable = overTable && cube.position.y + height >= tabletop;
            const surface = onTable ? tabletop : -0.65;
            if (velocity.y <= 0 && cube.position.y - height <= surface) {
                cube.position.y = surface + height;
                velocity.y = velocity.y < -0.3 ? -velocity.y * restitution : 0;
                const drag = Math.exp(-13 * step);
                velocity.x *= drag;
                velocity.z *= drag;
                if (velocity.y === 0) {
                    cube.quaternion.identity();
                    cube.position.y = surface + halfSize;
                }
            }
        }
    }

    globalThis.updateSO101Cube = (model, input, time, types) => {
        const robot = model.robotModel;
        const root = model.robotEntity?.object3D;
        const tip = robot?.links?.gripper_frame_link;
        const jaw = robot?.joints?.gripper;
        if (!root || !tip || !jaw) return;
        let state = states.get(model);
        if (state?.root !== root) {
            state?.table.removeFromParent();
            state?.cube.removeFromParent();
            state = createState(root, tip, types, time);
            state.root = root;
            states.set(model, state);
        }
        const { cube, target, previous, velocity, orientation, inverse, gripOffset } = state;
        const dt = Math.min(0.05, Math.max(0, time - state.time));
        state.time = time;
        const triggerDown = Boolean(input?.gamepads?.right?.gamepad?.buttons?.[0]?.pressed);
        root.worldToLocal(tip.getWorldPosition(target));
        root.getWorldQuaternion(inverse).invert();
        tip.getWorldQuaternion(orientation).premultiply(inverse);

        if (triggerDown && !state.triggerWasDown && cube.position.distanceTo(target) <= 0.046) {
            state.held = true;
            previous.copy(cube.position);
            velocity.set(0, 0, 0);
            gripOffset.copy(orientation).invert().multiply(cube.quaternion);
        }
        if (!triggerDown) state.held = false;
        state.triggerWasDown = triggerDown;
        jaw.setJointValue(triggerDown ? (state.held ? 0.52 : 0) : 1.40);

        if (state.held) {
            cube.position.copy(target);
            cube.quaternion.copy(orientation).multiply(gripOffset);
            if (dt > 0) velocity.subVectors(cube.position, previous).multiplyScalar(1 / dt).clampLength(0, 1.7);
            previous.copy(cube.position);
        } else if (dt > 0) {
            stepFreeBody(state, dt);
        }
    };
})();
