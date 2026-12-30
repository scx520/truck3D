"""Run in Blender after opening HOWO-Tractor.blend; argument is the output directory."""
import bpy, sys
from pathlib import Path
from mathutils import Vector
folder=Path(sys.argv[-1]);folder.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
sc.cycles.samples=4
sc.cycles.use_adaptive_sampling=False
sc.render.use_persistent_data=True
sc.render.resolution_x=1152;sc.render.resolution_y=648
cam=sc.camera
target=Vector((0,2.03,2.867))
direction=(cam.location-target).normalized()
def ease(f,start,end):
    t=min(1,max(0,(f-start)/(end-start)))
    return t*t*(3-2*t)
for i in range(157):
    outfile=folder/('%03d.png'%i)
    if outfile.exists(): continue
    f=1+i*389/156
    sc.frame_set(int(f),subframe=f%1)
    u=ease(f,221,325)
    v=ease(f,315,389)
    w=ease(f,238,389)
    center=target.lerp(Vector((0,2.08,1.92)),u).lerp(Vector((0,3.332,1.694)),v)
    cam.data.lens=131-46*w
    width=14.61-.58*u-4.25*v
    cam.location=center+direction.lerp(Vector((-7,-6,2.675)).normalized(),w).normalized()*(width*cam.data.lens/36)
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(outfile)
    bpy.ops.render.render(write_still=True)
