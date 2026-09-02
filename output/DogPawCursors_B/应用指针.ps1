$ErrorActionPreference = "Stop"
$dst = Join-Path $env:LOCALAPPDATA "DogPawCursors\DogPawCursors_B"
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item (Join-Path $PSScriptRoot "*.cur") $dst -Force
Copy-Item (Join-Path $PSScriptRoot "*.ani") $dst -Force
$map = @{ "Arrow" = "arrow.cur"; "Help" = "help.cur"; "AppStarting" = "work.ani"; "Wait" = "busy.ani"; "Crosshair" = "cross.cur"; "IBeam" = "text.cur"; "NWPen" = "pen.cur"; "No" = "no.cur"; "SizeNS" = "vResize.cur"; "SizeWE" = "hResize.cur"; "SizeNWSE" = "d1Resize.cur"; "SizeNESW" = "d2Resize.cur"; "SizeAll" = "move.cur"; "UpArrow" = "up.cur"; "Hand" = "link.cur" }
foreach ($k in $map.Keys) { Set-ItemProperty "HKCU:\Control Panel\Cursors" $k (Join-Path $dst $map[$k]) }
reg.exe add "HKCU\Control Panel\Cursors" /ve /t REG_SZ /d "汪汪指针 · 巧克力拉布拉多" /f | Out-Null
Add-Type -Name U -Namespace W -MemberDefinition '[DllImport("user32.dll")] public static extern bool SystemParametersInfo(int a, int b, IntPtr c, int d); [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr LoadCursorFromFile(string p); [DllImport("user32.dll")] public static extern bool SetSystemCursor(IntPtr h, int id);'
if (-not [W.U]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x03)) {
    [W.U]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x00) | Out-Null
}
$ocr = @{ "arrow.cur" = 32512; "text.cur" = 32513; "busy.ani" = 32514; "cross.cur" = 32515; "up.cur" = 32516; "d1Resize.cur" = 32642; "d2Resize.cur" = 32643; "hResize.cur" = 32644; "vResize.cur" = 32645; "move.cur" = 32646; "no.cur" = 32648; "link.cur" = 32649; "work.ani" = 32650; "help.cur" = 42658 }
foreach ($k in $ocr.Keys) {
    $h = [W.U]::LoadCursorFromFile((Join-Path $dst $k))
    if ($h -ne [IntPtr]::Zero) { [W.U]::SetSystemCursor($h, $ocr[$k]) | Out-Null }
}
Write-Host "已应用指针方案:汪汪指针 · 巧克力拉布拉多 （如个别程序未刷新，注销后重新登录即可）"
