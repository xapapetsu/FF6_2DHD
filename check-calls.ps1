param([string]$Dll,[string]$Game=$env:FF6_GAME)
# Unity in this game has unused functions cut out. A call to one of them builds fine and fails only while playing. This finds such calls beforehand.
$g="$Game\BepInEx"; Add-Type -Path "$g\core\Mono.Cecil.dll"
$res=New-Object Mono.Cecil.DefaultAssemblyResolver; "$g\interop","$g\core","$Game\dotnet" | ForEach-Object { $res.AddSearchDirectory($_) }
$rp=New-Object Mono.Cecil.ReaderParameters; $rp.AssemblyResolver=$res; $a=[Mono.Cecil.AssemblyDefinition]::ReadAssembly($Dll,$rp)
$types=@($a.MainModule.Types)+@($a.MainModule.Types | ForEach-Object { $_.NestedTypes }); $seen=@{}; $script:bad=0
function Test-Calls($m,$depth,$from){ if(-not $m.HasBody){return}
  foreach($i in $m.Body.Instructions){ $o=$i.Operand; if($o -is [Mono.Cecil.MethodReference]){ $k=$o.FullName; if($seen[$k]){continue}; $seen[$k]=1; $d=$null; try{$d=$o.Resolve()}catch{}
    if($null -eq $d){ if($o.DeclaringType -isnot [Mono.Cecil.ArrayType]){ $script:bad++; "MISSING $k  (from $from)" } }
    elseif($depth -gt 0 -and $d.Module.Name -match '^Unity|^Il2Cpp(mscorlib|System)|Assembly-CSharp'){ Test-Calls $d ($depth-1) "$from > $($d.DeclaringType.Name).$($d.Name)" } } } }
foreach($t in $types){ foreach($m in $t.Methods){ Test-Calls $m 2 "$($t.Name).$($m.Name)" } }
$a.Dispose(); "calls checked: $($seen.Count), missing: $($script:bad)"; if($script:bad){ exit 1 }
