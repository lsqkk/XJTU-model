# Historical one-off script from the pre-2026-12-18 layout.
# The paths and Chinese names below intentionally reflect that old layout and are not runnable as-is.
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath '.').Path
if($root -ne 'D:\git\lsqkk\兴庆校区模型'){throw $root}
if ((Get-FileHash 兴庆校区.blend).Hash -ne (Get-FileHash 兴庆校区_铜像前.blend).Hash){throw 'source changed'}
if (Test-Path -LiteralPath '归档/文件索引.csv'){throw 'already archived'}
$files=@(Get-ChildItem -LiteralPath $root -File)+@(Get-ChildItem -LiteralPath review,film,frames -File)
$items=foreach($f in $files){
 $folder=$f.Directory.Name
 $name=$f.Name
 $to=$null
 if($folder -eq 'review'){
  if ($name -match '^(盛宣怀像对照|主楼环廊对照|东南片区对照|南轴对照|环廊航拍核对|馆名字形)\.'){continue}
  if ($name -match '^afterSheng'){$to='review/盛宣怀'}
  elseif ($name -match '^prev6'){$to='归档/测试图/铜像调整前'}
  elseif ($name -match '^after'){$to='review/分区渲染'}
  elseif ($name -match '^(old|before|prev)'){$to='归档/测试图/历次修改前'}
  elseif ($f.Extension -in '.txt','.json'){$to='工程资料/历史核验'}
  elseif ($name -match '^(new|Sheng|SiYuan|Centenary|South|Wings|Court)'){$to='归档/测试图/早期主楼与地标'}
  else {$to='review/单项对照'}
 }elseif($folder -in 'film','frames'){$to="归档/视频制作/$folder"}
 elseif($name -in '兴庆校区.blend','Xingqing.mp4','organize6.ps1'){continue}
 elseif($name -eq '交付说明.md'){$to='归档/原始说明'}
 elseif($name -eq '兴庆校区平面图.jpg'){$to='工程资料/地图'}
 elseif($f.Extension -eq '.blend'){$to='归档/历史工程'}
 elseif($f.Extension -eq '.py'){$to='工程资料/脚本'}
 elseif($f.Extension -eq '.bin'){$to='工程资料/网格数据'}
 elseif($f.Extension -eq '.osm'){$to='工程资料/地图'}
 elseif($f.Extension -eq '.txt'){$to='工程资料/素材索引'}
 elseif($f.Extension -eq '.wav'){$to='归档/视频制作'}
 elseif($f.Extension -eq '.log'){$to='归档/日志'}
 elseif($f.Extension -in '.jpg','.png'){
  if($f.BaseName -match '^(ins[679]|alt3|center3|front3|mao3|mus3|seal3|signature|sedum|calligraphy|letters|relief|musrect|gate|front|plate2)$'){$to='工程资料/建模参考'}
  elseif($f.BaseName -match '^(sheet|bridge|ringref|detail4|corner4|side4|find|zoom|pano|gate|roof|fields|stat|sheng|[0-9]+_)'){$to='归档/抽帧与照片裁切'}
  else{$to='归档/测试图/过程预览'}
 }
 if($to){
  $dest=[IO.Path]::GetFullPath((Join-Path $root "$to/$name"))
  if(!$dest.StartsWith($root+'\') -or (Test-Path -LiteralPath $dest)){throw $dest}
  [pscustomobject]@{Original=[IO.Path]::GetRelativePath($root,$f.FullName);Current=[IO.Path]::GetRelativePath($root,$dest);Bytes=$f.Length}
 }
}
if(($items|Group-Object Current |Where-Object Count -gt 1)){throw 'duplicate'}
foreach($d in ($items.Current |ForEach-Object {Split-Path $_ -Parent}|Sort-Object -Unique)){
 New-Item -ItemType Directory -Force -Path $d | Out-Null
 if ((Get-Item -LiteralPath $d).Attributes -band [IO.FileAttributes]::ReparsePoint){throw $d}
}
$items|Export-Csv -LiteralPath '归档/文件索引.csv' -Encoding utf8BOM -NoTypeInformation
Copy-Item -LiteralPath 兴庆校区_铜像复核.blend -Destination 兴庆校区.blend -Force
foreach($item in $items){Move-Item -LiteralPath $item.Original -Destination $item.Current}
foreach($item in $items){if((Get-Item -LiteralPath $item.Current).Length -ne $item.Bytes){throw $item.Current}}
$items.Count
Get-ChildItem -Name
