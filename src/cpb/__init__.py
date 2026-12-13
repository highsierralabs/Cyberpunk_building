"""Cyberpunk Building: the scene package.

`cpb.core` is the shared kit and the contracts (T00). Each part of the scene is a
subpackage `cpb.<module>` with one entry point, `build(ctx)`, run by `src/build.py` in the
order of `cpb.core.scene.MODULES`. A module that is not on disk is reported as not present
and the build goes on without it.
"""
