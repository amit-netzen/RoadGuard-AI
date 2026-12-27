$ErrorActionPreference='Stop'
$base='https://huggingface.co/datasets/ashmeera/rdd2022-yolo/resolve/main/India'
foreach($split in 'train','val'){
    $folder="training_data/$split"
    New-Item -ItemType Directory -Force "$folder/images","$folder/labels" | Out-Null
    $items=Invoke-RestMethod "https://huggingface.co/api/datasets/ashmeera/rdd2022-yolo/tree/main/India/labels/$split"
    $count=if($split -eq 'train'){96}else{32}
    $items | Where-Object size -gt 0 | Select-Object -First $count | ForEach-Object -Parallel {
        $n=[IO.Path]::GetFileNameWithoutExtension($_.path)
        if($n -notmatch '^India_[0-9]+$'){throw 'Unexpected sample ID'}
        $label="$using:folder/labels/$n.txt"
        $img="$using:folder/images/$n.jpg"
        if((Test-Path $label) -and (Test-Path $img)){return}
        $lines=curl.exe -fsSL --max-time 25 --retry 3 "$using:base/labels/$using:split/$n.txt"
        if($LASTEXITCODE){throw $n}
        $mapped=foreach($line in $lines){
            if($line -match '^([0356]) (.*)$'){
                $id=@{'0'=0;'3'=0;'5'=0;'6'=1}[$Matches[1]]
                "$id $($Matches[2])"
            }
        }
        if($mapped){
            curl.exe -fsSL --max-time 25 --retry 3 "$using:base/images/$using:split/$n.jpg" -o $img
            if($LASTEXITCODE){throw $n}
            $mapped | Set-Content $label -Encoding ascii
        }
    } -ThrottleLimit 6
    Get-ChildItem "$folder/labels/*.txt" | Get-Content | Group-Object { $_.Split(' ')[0] } | Select-Object Name,Count
}

