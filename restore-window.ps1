# The game minimises itself when another window takes the focus. This brings it back to the front.
# The game also owns the mod loader's text window, so look for the real game window by its class.
Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern bool ShowWindowAsync(IntPtr h,int c); [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindowEx(IntPtr p,IntPtr after,string cls,string title); [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);'
$id = (Get-Process 'FINAL FANTASY VI' -ErrorAction Stop | Select-Object -First 1).Id
$h = [IntPtr]::Zero; $p = [uint32]0
while ($true) { $h = [W.U]::FindWindowEx([IntPtr]::Zero, $h, 'UnityWndClass', [NullString]::Value); if ($h -eq [IntPtr]::Zero) { break }; $null = [W.U]::GetWindowThreadProcessId($h, [ref]$p); if ($p -eq $id) { break } }
if ($h -eq [IntPtr]::Zero) { 'The game window was not found.'; exit 1 }
$null = [W.U]::ShowWindowAsync($h, 9); Start-Sleep -Milliseconds 700; $null = [W.U]::SetForegroundWindow($h); Start-Sleep -Milliseconds 900
"minimised: $([W.U]::IsIconic($h)), game in front: $([W.U]::GetForegroundWindow() -eq $h)"
