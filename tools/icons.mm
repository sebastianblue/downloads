// Draws the Sebastian Blue app icons at 1024 px: icons <outdir>
// bluewire, bluebell (ink/blue/paper family) and porta-warp, blue-room (marbled family).
#import <Cocoa/Cocoa.h>
#include <cmath>
using C=unsigned;
static constexpr C ink=0x142436,paper=0xf5f1e7,blue=0x2048ee,light=0x8bd6ff,
    green=0x2f9e5b,purple=0x7a2a6e,salmon=0xf2a07b,yellow=0xe8b839,mblue=0x2c55d6,cream=0xefe8d6;
static CGColorRef col(C c,CGFloat a=1){return CGColorCreateSRGB((c>>16)/255.,((c>>8)&255)/255.,(c&255)/255.,a);}
static void fill(CGContextRef g,C c,CGFloat a=1){CGColorRef k=col(c,a);CGContextSetFillColorWithColor(g,k);CGColorRelease(k);}
static void stroke(CGContextRef g,C c,CGFloat w,CGFloat a=1){CGColorRef k=col(c,a);CGContextSetStrokeColorWithColor(g,k);CGContextSetLineWidth(g,w);CGColorRelease(k);}
static void rrect(CGContextRef g,CGRect r,CGFloat rad){CGPathRef p=CGPathCreateWithRoundedRect(r,rad,rad,nullptr);CGContextAddPath(g,p);CGPathRelease(p);}

// macOS grid: 824 px body centred in 1024, continuous-ish corners, soft drop shadow.
static void body(CGContextRef g,C bg){
    CGRect r=CGRectMake(100,100,824,824);
    CGContextSaveGState(g);
    CGColorRef sh=col(0x000000,.28);CGContextSetShadowWithColor(g,CGSizeMake(0,-10),28,sh);CGColorRelease(sh);
    fill(g,bg);rrect(g,r,185);CGContextFillPath(g);
    CGContextRestoreGState(g);
    rrect(g,r,185);CGContextClip(g);
}
// Marbled field like the plug-ins' live artwork: bands of colour pushed around by a few sines.
static void marble(CGContextRef g,CGRect area,double seed){
    C bands[]={green,purple,salmon,green,yellow,mblue,green,purple};
    int n=sizeof bands/sizeof*bands;
    for(int px=0;px<(int)area.size.width;px+=4)for(int py=0;py<(int)area.size.height;py+=4){
        double x=px/area.size.width,y=py/area.size.height;
        double v=y*2.2+0.32*sin(6.1*x+seed)+0.21*sin(9.7*y+3.1*x+seed*1.7)+0.13*sin(17*x-11*y+seed*0.5);
        int k=((int)floor(v*n*0.62)%n+n)%n;
        fill(g,bands[k]);CGContextFillRect(g,CGRectMake(area.origin.x+px,area.origin.y+py,4.6,4.6));
    }
}
static void bluewire(CGContextRef g){
    body(g,ink);
    // Six meter bars as in the Bluewire panel, plus the wire that carries them away.
    CGFloat hs[]={210,420,600,330,500,250};
    for(int i=0;i<6;i++){fill(g,i%2?light:blue);rrect(g,CGRectMake(262+i*90,560-hs[i]/2,56,hs[i]),28);CGContextFillPath(g);}
    stroke(g,paper,26);CGContextSetLineCap(g,kCGLineCapRound);
    CGContextMoveToPoint(g,200,250);CGContextAddCurveToPoint(g,380,140,640,330,824,210);CGContextStrokePath(g);
    fill(g,paper);CGContextFillEllipseInRect(g,CGRectMake(800,186,48,48));
}
static void bluebell(CGContextRef g){
    body(g,paper);
    CGFloat cx=512,cy=590,r=250;
    // three cables hanging from the flower, drawn first so the petals sit on top
    stroke(g,ink,24);CGContextSetLineCap(g,kCGLineCapRound);
    for(int i=-1;i<=1;i++){CGContextMoveToPoint(g,cx,cy);CGContextAddCurveToPoint(g,cx+i*20,360,cx+i*150,300,cx+i*190,190);CGContextStrokePath(g);}
    for(int i=-1;i<=1;i++){fill(g,ink);CGContextFillEllipseInRect(g,CGRectMake(cx+i*190-26,190-26,52,52));}
    for(int i=0;i<5;i++){
        double a=M_PI/2+i*2*M_PI/5;
        fill(g,i%2?light:blue);
        CGContextFillEllipseInRect(g,CGRectMake(cx+cos(a)*r*.58-r*.42,cy+sin(a)*r*.58-r*.42,r*.84,r*.84));
    }
    fill(g,ink);CGContextFillEllipseInRect(g,CGRectMake(cx-r*.24,cy-r*.24,r*.48,r*.48));
}
static void portaWarp(CGContextRef g){
    body(g,cream);
    // A cassette with a marbled window.
    CGRect shell=CGRectMake(170,250,684,470);
    fill(g,ink);rrect(g,shell,48);CGContextFillPath(g);
    CGRect label=CGRectInset(shell,46,46);label.size.height-=110;label.origin.y+=110;
    CGContextSaveGState(g);rrect(g,label,22);CGContextClip(g);marble(g,label,1.3);CGContextRestoreGState(g);
    CGRect win=CGRectMake(330,470,364,118);
    fill(g,cream);rrect(g,win,59);CGContextFillPath(g);
    for(int i=0;i<2;i++){
        CGFloat x=i?635:389;
        fill(g,ink);CGContextFillEllipseInRect(g,CGRectMake(x-44,529-44,88,88));
        fill(g,cream);for(int t=0;t<6;t++){double a=t*M_PI/3;CGContextFillEllipseInRect(g,CGRectMake(x+cos(a)*30-8,529+sin(a)*30-8,16,16));}
    }
    fill(g,ink);CGContextMoveToPoint(g,300,250);CGContextAddLineToPoint(g,340,330);CGContextAddLineToPoint(g,684,330);CGContextAddLineToPoint(g,724,250);CGContextFillPath(g);
    fill(g,cream);for(int i=0;i<4;i++)CGContextFillEllipseInRect(g,CGRectMake(395+i*78,278,26,26));
}
static void blueRoom(CGContextRef g){
    body(g,cream);
    CGRect band=CGRectMake(100,300,824,420);
    marble(g,band,4.2);
    // grains: outlined slices like the plug-in's playback markers
    stroke(g,0xffffff,12);
    CGFloat gy[]={620,560,500,440,380},gx[]={360,250,420,300,220},gw[]={420,380,300,340,260};
    for(int i=0;i<5;i++){rrect(g,CGRectMake(gx[i],gy[i]-18,gw[i],36),10);CGContextStrokePath(g);}
    stroke(g,0xffffff,10);
    for(int i=0;i<3;i++){CGFloat y=gy[i*2]+0;CGContextMoveToPoint(g,gx[i*2]+40,y);CGContextAddLineToPoint(g,gx[i*2]+4,y);CGContextStrokePath(g);}
}

// Small teal desktop with a partly filled progress bar and a broken signal.
static void buffering(CGContextRef g){
    body(g,0x007c7d);
    auto rect=[&](C c,int x,int y,int w,int h){fill(g,c);CGContextFillRect(g,CGRectMake(x,y,w,h));};
    rect(ink,199,260,650,464);
    rect(0xffffff,182,282,650,464);
    rect(0xc1c1c1,196,282,636,450);
    rect(0x000085,214,616,586,98);
    rect(0xffffff,234,640,48,48);
    rect(0xc1c1c1,718,634,62,62);
    rect(0x101b1d,222,434,570,154);
    int levels[]={1,2,4,6,3,2,4,1,0,0,2,4,3,1,0,4,6,2,1};
    for(int i=0;i<19;i++)for(int j=0;j<levels[i];j++)
        rect(j==5?0xff6049:0x69fa73,238+i*29,450+j*21,22,15);
    rect(0x696969,222,318,570,94);
    rect(0xf8f8f8,231,318,561,85);
    for(int i=0;i<6;i++)rect(0x0000ae,243+53*i,330,42,62);
}

int main(int argc,char** argv){@autoreleasepool{
    NSString* out=argc>1?@(argv[1]):@".";
    struct{const char* name;void(*draw)(CGContextRef);}icons[]={{"bluewire",bluewire},{"bluebell",bluebell},{"porta-warp",portaWarp},{"blue-room",blueRoom},{"buffering-ii",buffering}};
    for(auto& ic:icons){
        CGColorSpaceRef cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        CGContextRef g=CGBitmapContextCreate(nullptr,1024,1024,8,0,cs,kCGImageAlphaPremultipliedLast);
        CGContextSetShouldAntialias(g,true);ic.draw(g);
        CGImageRef img=CGBitmapContextCreateImage(g);
        NSBitmapImageRep* rep=[[NSBitmapImageRep alloc]initWithCGImage:img];
        [[rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:[out stringByAppendingFormat:@"/%s.png",ic.name] atomically:YES];
        CGImageRelease(img);CGContextRelease(g);CGColorSpaceRelease(cs);
    }
}}
