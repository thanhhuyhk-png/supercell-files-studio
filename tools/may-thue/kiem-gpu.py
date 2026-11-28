"""Preflight for a rented Linux GPU: is Blender drawing with the NVIDIA card, or did it fall back to the CPU (llvmpipe)?

  blender -b --factory-startup --python-exit-code 1 -P kiem-gpu.py
Prints one line KIEM-GPU {...}; exits 1 when the renderer is a software one, so the run script stops before paying for
hours of CPU rendering.
"""
import json
import os
import sys
import tempfile

import bpy
import gpu

# in background mode Blender opens the GPU only when a render starts: render one tiny Eevee frame first
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 64, 36
sc.eevee.taa_render_samples = 1
sc.render.filepath = os.path.join(tempfile.gettempdir(), 'kiem-gpu.png')
bpy.ops.render.render(write_still=True)
ten = gpu.platform.renderer_get()
hang = gpu.platform.vendor_get()
phan_mem = any(k in ten.lower() for k in ('llvmpipe', 'softpipe', 'swrast', 'software'))
print('KIEM-GPU ' + json.dumps({'vendor': hang, 'renderer': ten, 'backend': gpu.platform.backend_type_get(), 'cpu': phan_mem}))
sys.exit(1 if phan_mem else 0)
