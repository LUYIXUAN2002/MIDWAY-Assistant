"""Use one installed Windows voice per language when available."""
import re
from base64 import b64encode

def announcement(line):
    places=re.findall(r'row (\d+) column (\d+)',line)
    if places:
        zh='大金袋可能在'+ '，'.join(f'第{r}行第{c}列' for r,c in places)
    elif line=='No reliable map':
        zh='无法确认地图'
    else:
        zh='请查看地图'
    return line+'|'+b64encode(zh.encode('utf-8')).decode('ascii')

SCRIPT="""Add-Type -AssemblyName System.Speech
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.Rate=2
$voices=@($s.GetInstalledVoices() | Where-Object {$_.Enabled} | ForEach-Object {$_.VoiceInfo})
$en=$voices | Where-Object {$_.Culture.Name -like 'en-*'} | Select-Object -First 1
$zh=$voices | Where-Object {$_.Culture.Name -in 'zh-CN','zh-SG','zh-TW'} | Select-Object -First 1
while ($null -ne ($line=[Console]::ReadLine())) {
    $parts=$line.Split('|')
    if ($en) { $s.SelectVoice($en.Name); $s.Speak($parts[0]) }
    if ($zh) {
        $s.SelectVoice($zh.Name)
        $s.Speak([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($parts[1])))
    }
}"""
