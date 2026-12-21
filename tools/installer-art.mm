// installer-art <icon.png> <out-dir>
// Draws the macOS Installer background for one product, in light and dark, at 1x and 2x.
// Installer shows it behind the whole window, so the art stays in the bottom-left under the step list.
#import <Cocoa/Cocoa.h>
static void draw(NSImage* icon,bool dark,CGFloat scale,NSString* path){
    const CGFloat W=620,H=418;
    NSBitmapImageRep* rep=[[NSBitmapImageRep alloc]initWithBitmapDataPlanes:nil pixelsWide:W*scale pixelsHigh:H*scale bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
    rep.size=NSMakeSize(W,H);
    [NSGraphicsContext saveGraphicsState];
    NSGraphicsContext.currentContext=[NSGraphicsContext graphicsContextWithBitmapImageRep:rep];
    NSColor* bg=dark?[NSColor colorWithSRGBRed:.059 green:.102 blue:.157 alpha:1]:[NSColor colorWithSRGBRed:.961 green:.945 blue:.906 alpha:1];
    [bg setFill];NSRectFill(NSMakeRect(0,0,W,H));
    // Icon, large and partly off the corner, under the sidebar.
    [icon drawInRect:NSMakeRect(-46,-40,250,250) fromRect:NSZeroRect operation:NSCompositingOperationSourceOver fraction:dark?.9:1];
    // A thin blue rule along the bottom, the Bluewire accent.
    [[NSColor colorWithSRGBRed:.125 green:.282 blue:.933 alpha:1]setFill];NSRectFill(NSMakeRect(0,0,W,4));
    [NSGraphicsContext restoreGraphicsState];
    [[rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:path atomically:YES];
}
int main(int argc,char** argv){@autoreleasepool{
    if(argc<3){fprintf(stderr,"usage: installer-art icon.png outdir\n");return 2;}
    NSImage* icon=[[NSImage alloc]initWithContentsOfFile:@(argv[1])];if(!icon)return 1;
    NSString* out=@(argv[2]);
    for(int d=0;d<2;d++)for(int s=1;s<=2;s++)
        draw(icon,d,s,[out stringByAppendingFormat:@"/bg%@%@.png",d?@"-dark":@"",s==2?@"@2x":@""]);
}}
