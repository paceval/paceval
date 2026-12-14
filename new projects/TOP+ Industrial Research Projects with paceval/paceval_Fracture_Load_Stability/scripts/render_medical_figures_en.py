#!/usr/bin/env python3
"""Recreate English educational medical figures from original, archived sources.

The photographs/medical artwork are cropped from the V0.5 archive without changing
anatomical content. The FE damage/mesh figures are regenerated from V0.5's saved
results/summary.json and results/mesh.npz, not from invented points or new FE
solves. Does not change V0.8 numerical experiments.
"""
from __future__ import annotations
from pathlib import Path
import io, json, zipfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/'figures'
V05=ROOT/'data/figure_source_assets_v05.zip'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NAVY='#102a3a'; TEAL='#0a848e'; PALE='#f1f8f8'; GREY='#405a68'


def font(n:int,bold=False): return ImageFont.truetype(FONT_B if bold else FONT,n)
def text(draw,xy,s,size=32,color=NAVY,bold=False,spacing=9):draw.multiline_text(xy,s,font=font(size,bold),fill=color,spacing=spacing)
def load_arch(z,name): return Image.open(io.BytesIO(z.read('paceval_fracture_v05/'+name))).convert('RGB')


def draw_cards(groups,destination,source):
    """Two rows, one illustration per row. All explanatory text is new and English."""
    W,H=1400,35+len(groups)*445
    im=Image.new('RGB',(W,H),'#ffffff');d=ImageDraw.Draw(im)
    for i,(src_num,head,desc,ex) in enumerate(groups):
        y=25+i*445
        d.rounded_rectangle((24,y,1375,y+430),radius=28,fill=PALE,outline='#cddfdf',width=3)
        d.rounded_rectangle((45,y+25,422,y+402),radius=24,fill='white')
        bx=source.width/4 if len(source)==4 else source.width/3
        # Crop original artistic anatomy only; discard all German prose and headings.
        x0=round(src_num*bx)
        crop=source.crop((x0+20,51,x0+round(bx)-20,245 if len(source)==4 else 208))
        crop.thumbnail((335,327),Image.Resampling.LANCZOS)
        im.paste(crop,(65+(330-crop.width)//2,y+48+(322-crop.height)//2))
        text(d,(472,y+40),head,51,bold=True)
        text(d,(474,y+125),desc,33,color=GREY)
        d.rounded_rectangle((464,y+295,1302,y+380),radius=19,fill='white')
        text(d,(488,y+317),'Example: '+ex,27,color=TEAL,bold=False)
    im.save(FIG/destination,optimize=True)


def make_cover(z):
    src=load_arch(z,'cover.jpg')
    W,H=1660,1050
    im=Image.new('RGB',(W,H),'#f8fbfc');d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,16),fill=TEAL)
    text(d,(68,48),'HEALING TIBIAL FRACTURE',58,bold=True)
    text(d,(70,134),'Educational illustration: callus and mechanical load transfer',29,color=GREY)
    # Patient-style conceptual art cropped from source without touching anatomical pixels.
    crop=src.crop((140,2,336,673))
    crop=crop.resize((260,850),Image.Resampling.LANCZOS)
    im.paste(crop,(148,172))
    d.rounded_rectangle((96,246,350,305),radius=18,fill='white')
    text(d,(120,259),'Fixation plate',28,bold=True)
    # Reuse actual historical callus/fracture close-ups, not generated patient data.
    top=src.crop((330,72,506,249)).resize((262,263),Image.Resampling.LANCZOS)
    bot=src.crop((330,243,506,419)).resize((262,263),Image.Resampling.LANCZOS)
    for art, yy in [(top,267),(bot,617)]:
        mask=Image.new('L',art.size,0)
        md=ImageDraw.Draw(mask);md.ellipse((6,6,256,257),fill=255)
        im.paste(art,(534,yy),mask)
        d.ellipse((540,yy+6,790,yy+257),outline=TEAL,width=7)
    # Hand-set clear English descriptions, no overlaid German labels.
    d.rounded_rectangle((848,265,1578,543),radius=28,fill='white',outline='#b8d7dc',width=4)
    text(d,(882,296),'Fracture gap',43,bold=True)
    text(d,(884,377),'A visible discontinuity in\nthe conceptual bone. This is\nnot an individual CT scan.',31,color=GREY)
    d.rounded_rectangle((848,617,1578,895),radius=28,fill='white',outline='#b8d7dc',width=4)
    text(d,(881,650),'Callus formation',42,bold=True)
    text(d,(883,737),'Healing tissue can gradually\nparticipate in load transfer.\nStrength is not inferred here.',31,color=GREY)
    d.line((789,394,843,394),fill=TEAL,width=7)
    d.polygon([(843,378),(843,410),(869,394)],fill=TEAL)
    d.line((789,746,843,746),fill=TEAL,width=7)
    d.polygon([(843,730),(843,762),(869,746)],fill=TEAL)
    text(d,(504,934),'Fixation hardware is illustrated but NOT represented',29,color=NAVY,bold=True)
    text(d,(505,980),'in the current numerical V0.8 finite-element model.',29,color=NAVY)
    im.save(FIG/'cover.jpg',quality=95,subsampling=0)


def make_load_panels(z):
    src1=load_arch(z,'loads1.jpg')
    src2=load_arch(z,'loads2.jpg')
    im1=Image.new('RGB',(4,1))  # length-only sentinel for the crop helper
    im2=Image.new('RGB',(3,1))
    # Crop function uses len(source) for panel count; actual image has no len.
    def source_obj(img,n):
        class S:
            def __init__(self,img,n):self.image=img;self.width=img.width;self.n=n
            def __len__(self):return self.n
            def crop(self,*args):return self.image.crop(*args)
        return S(img,n)
    s1=source_obj(src1,4);s2=source_obj(src2,3)
    draw_cards([
        (0,'Axial compression','A compressive force acts\nalong the long axis.','standing or walking'),
        (1,'Axial tension','A tensile force acts\nalong the long axis.','pulling or lifting')], 'loads1_axial_en.png', s1)
    draw_cards([
        (2,'Bending','A moment causes tension\nand compression across the bone.','carrying an object'),
        (3,'Torsion','A moment twists the bone\nabout its long axis.','turning the leg or arm')], 'loads1_bending_torsion_en.png', s1)
    draw_cards([
        (0,'Shear','Transverse forces tend to\nshift adjacent sections.','lateral loading'),
        (1,'Impact loading','A rapidly applied force\ncreates a short impulse.','stumbling or a sudden step')], 'loads2_shear_impact_en.png', s2)
    draw_cards([
        (2,'Repeated loading','Cyclic loads can accumulate\ndamage over many repetitions.','walking or repetitive activity')], 'loads2_cyclic_en.png', s2)
    # Preserve stable legacy paths with clean, English multi-panel snapshots.
    import PIL.Image
    def join(names,dst):
        ss=[Image.open(FIG/n).convert('RGB') for n in names]
        canvas=Image.new('RGB',(max(i.width for i in ss),sum(i.height for i in ss)),'white');h=0
        for i in ss:canvas.paste(i,(0,h));h+=i.height
        canvas.save(FIG/dst,quality=94)
    join(['loads1_axial_en.png','loads1_bending_torsion_en.png'],'loads1.jpg')
    join(['loads2_shear_impact_en.png','loads2_cyclic_en.png'],'loads2.jpg')


def make_callus():
    """Use the V0.6 analytic synthetic density rule, plotted on a Cartesian grid."""
    xx=np.linspace(-12.5,12.5,800)
    X,Y=np.meshgrid(xx,xx)
    R=np.hypot(X,Y)
    T=np.mod(np.arctan2(Y,X),2*np.pi)
    dens=np.where(T<1.5*np.pi,680+520*(R-4)/8,400)
    dens=np.ma.masked_where((R<4)|(R>12),dens)
    fig,ax=plt.subplots(1,2,figsize=(11.5,5.5),layout='constrained')
    cm=plt.get_cmap('viridis').copy();cm.set_bad('white')
    im=ax[0].imshow(dens,origin='lower',extent=(xx[0],xx[-1],xx[0],xx[-1]),cmap=cm,vmin=400,vmax=1400,interpolation='nearest')
    ax[0].set_title('Synthetic fracture-gap density',fontsize=16)
    fig.colorbar(im,ax=ax[0],label='mgHA/cm³',shrink=.82)
    cls=np.ma.masked_where((R<4)|(R>12),dens>=825)
    cm2=matplotlib.colors.ListedColormap(['#dba77d','#087f83']);cm2.set_bad('white')
    ax[1].imshow(cls,origin='lower',extent=(xx[0],xx[-1],xx[0],xx[-1]),cmap=cm2,interpolation='nearest',vmin=0,vmax=1)
    ax[1].set_title('Two-zone callus: threshold 825 mgHA/cm³',fontsize=16)
    for a in ax:
        a.set_aspect('equal');a.set_xlabel('x [mm]',fontsize=13);a.set_ylabel('y [mm]',fontsize=13)
        a.set_xlim(-13,13);a.set_ylim(-13,13)
    fig.savefig(FIG/'v06_callus.png',dpi=180)
    plt.close(fig)


def make_mesh_damage(z):
    # Load original archived numerical observations. No data are sampled from pictures.
    with np.load(io.BytesIO(z.read('paceval_fracture_v05/results/mesh.npz'))) as m:
        nodes=m['nodes'];tetra=m['tetra'];region=m['region'];damage=m['damage']
    s=json.loads(z.read('paceval_fracture_v05/results/summary.json'))
    centroids=nodes[tetra].mean(axis=1)
    colors=['#a2b0bc','#d5dce1','#008d91','#df975c']
    labs=['Cortical bone (model)','Trabecular bone (model)','Harder callus','Softer callus']
    fig=plt.figure(figsize=(9,7.7))
    ax=fig.add_axes([.09,.24,.77,.65],projection='3d')
    for j in range(4):
        mask=region==j
        ax.scatter(*centroids[mask].T,s=6,c=colors[j],alpha=.85,label=labs[j])
    ax.set_box_aspect((24,24,60));ax.set_xlabel('x [mm]',labelpad=2,fontsize=11);ax.set_ylabel('y [mm]',labelpad=2,fontsize=11);ax.set_zlabel('z [mm]',labelpad=5,fontsize=11)
    ax.view_init(15,-55);ax.set_title('Tetrahedral centroids and model tissue classes',fontsize=16,pad=8)
    handles, labels=ax.get_legend_handles_labels()
    fig.legend(handles,labels,loc='lower center',bbox_to_anchor=(.50,.02),ncol=2,fontsize=11,frameon=False)
    fig.savefig(FIG/'mesh_tissue_en.png',dpi=200);plt.close(fig)

    fig=plt.figure(figsize=(9,7.7));ax=fig.add_axes([.07,.15,.68,.74],projection='3d')
    mask=centroids[:,1]<0
    sc=ax.scatter(*centroids[mask].T,c=damage[mask],s=9,cmap='magma',vmin=0,vmax=1)
    cb=fig.colorbar(sc,ax=ax,shrink=.60,pad=.08);cb.set_label('Damage variable d',fontsize=12)
    ax.set_box_aspect((24,24,60));ax.set_xlabel('x [mm]',labelpad=2,fontsize=11);ax.set_ylabel('y [mm]',labelpad=2,fontsize=11);ax.set_zlabel('z [mm]',labelpad=5,fontsize=11)
    ax.view_init(15,-55);ax.set_title('Exploratory V0.5 damage at maximum compression',fontsize=15,pad=8)
    fig.savefig(FIG/'mesh_damage_en.png',dpi=200);plt.close(fig)

    colors2=['#007e82','#536d9a']
    legends=['Compression: 10 steps per ramp','Compression: 20 steps per ramp']
    keys=['Druck','Druck_fein']
    fig,ax=plt.subplots(figsize=(10.5,4.7))
    for key,col,lab in zip(keys,colors2,legends):
        hist=s['damage_histories'][key]
        xx=[r['amplitude']*.55 for r in hist]
        yy=[-r['reaction'][2]/1000 for r in hist]
        ax.plot(xx,yy,'-o',ms=2.8,lw=2.1,label=lab,color=col)
    ax.set(xlabel='Applied compression displacement [mm]',ylabel='Reaction force [kN]')
    ax.grid(alpha=.22);ax.legend(fontsize=11,frameon=False)
    fig.tight_layout();fig.savefig(FIG/'damage_force_en.png',dpi=200);plt.close(fig)

    fig,ax=plt.subplots(figsize=(10.5,4.7))
    for key,col,lab in zip(keys,colors2,legends):
        hist=s['damage_histories'][key]
        xx=np.linspace(0,2,len(hist))
        yy=[r['max_damage'] for r in hist]
        ax.plot(xx,yy,'-',lw=2.2,label=lab,color=col)
    ax.set(xlabel='Pseudo-time [s]',ylabel='Maximum local damage variable d',ylim=(0,1))
    ax.grid(alpha=.22);ax.legend(fontsize=11,frameon=False)
    fig.tight_layout();fig.savefig(FIG/'damage_state_en.png',dpi=200);plt.close(fig)
    # Stable filenames for README, now using faithfully computed graph panels.
    import PIL.Image
    def stacked(names,out):
        imgs=[Image.open(FIG/n).convert('RGB') for n in names]
        # create scaled panels of uniform width 1600 px
        panels=[]
        for im in imgs:
            h=round(im.height*1600/im.width)
            panels.append(im.resize((1600,h),Image.Resampling.LANCZOS))
        dst=Image.new('RGB',(1600,sum(i.height for i in panels)+30),'white')
        y=15
        for im in panels:dst.paste(im,(0,y));y+=im.height
        dst.save(FIG/out,optimize=True)
    stacked(['mesh_tissue_en.png','mesh_damage_en.png'],'mesh.png')
    stacked(['damage_force_en.png','damage_state_en.png'],'damage.png')


def main():
    FIG.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(V05) as z:
        make_cover(z)
        make_load_panels(z)
        make_mesh_damage(z)
    make_callus()
    print('English clinical illustrations regenerated from original source art and archived V0.5 FE results.')

if __name__=='__main__':main()
