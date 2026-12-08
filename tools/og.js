// The picture that shows when the link is shared: run on the home page at 1200 by 630, then take the screenshot.
document.documentElement.style.overflow = 'hidden';
document.body.innerHTML = `<div style="position:fixed;inset:0;display:flex;flex-direction:column;background:#f1f1ea">
<div style="height:128px;display:grid;place-items:center"><img src="assets/images/brand/logo.svg" style="height:94px;width:auto"></div>
<div class="rail" style="--rail:18px;z-index:3"><img src="assets/images/ui/star.webp" style="position:absolute;left:50%;top:50%;width:46px;height:46px;margin:-23px 0 0 -23px;filter:drop-shadow(0 2px 2px rgba(20,8,0,.6))"></div>
<div class="wallpaint" style="--dim:0;position:relative;flex:1">
<div style="position:absolute;left:0;right:0;bottom:0;height:46px;background:linear-gradient(#8d8b83,#6b6963)"></div><div style="position:absolute;left:0;right:0;bottom:46px;height:15px;background:linear-gradient(#f3f2ea,#cfcdc3)"></div>
<h1 style="position:absolute;left:64px;top:100px;margin:0;font-size:78px;line-height:1.02;color:#f4f3ec;white-space:nowrap">Doors are our name.<br>Wood is our strength.</h1>
<p style="position:absolute;left:66px;top:290px;margin:0;font-size:29px;color:#f4f3ec">Doors, windows and furniture in wood</p>
<img src="assets/images/doors/chakra-l.webp" style="position:absolute;right:70px;bottom:30px;height:440px;width:auto;filter:drop-shadow(0 10px 16px rgba(0,0,0,.5))"></div></div>`;
