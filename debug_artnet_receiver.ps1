<#
.SYNOPSIS
    Art-Net Receiver for Debugging (PowerShell Version)
    Author: Tomasz Gąsiorowski (agtom sp. z o.o.)
    
.DESCRIPTION
    Nasłuchuje pakietów Art-Net DMX na porcie 6454 i wyświetla wartości pierwszych 16 kanałów.
    Nie wymaga instalacji Pythona - działa natywnie w systemie Windows.
#>

param (
    [int]$Port = 6454
)

# Konfiguracja kolorów
$Host.UI.RawUI.WindowTitle = "Art-Net Debugger - Tomasz Gąsiorowski (agtom sp. z o.o.)"

Write-Host "=== Art-Net Receiver (PowerShell) ===" -ForegroundColor Green
Write-Host "Author: Tomasz Gąsiorowski (agtom sp. z o.o.)" -ForegroundColor Cyan
Write-Host "Listening on UDP Port: $Port" -ForegroundColor White
Write-Host "Press Ctrl+C to stop." -ForegroundColor Gray
Write-Host ""

try {
    $UdpClient = New-Object System.Net.Sockets.UdpClient $Port
}
catch {
    Write-Host "Błąd: Nie można otworzyć portu $Port. Być może jest już używany przez inny program (np. Q-SYS)?" -ForegroundColor Red
    exit
}

$RemoteEndPoint = New-Object System.Net.IPEndPoint ([System.Net.IPAddress]::Any, 0)
$LastTime = Get-Date

# Funkcja do rysowania pasków (prosta wersja ASCII)
function Get-Bar([byte]$val) {
    if ($val -eq 0) { return " " }
    if ($val -lt 64) { return "." }
    if ($val -lt 128) { return ":" }
    if ($val -lt 192) { return "I" }
    return "#"
}

try {
    while ($true) {
        if ($UdpClient.Available -gt 0) {
            $Data = $UdpClient.Receive([ref]$RemoteEndPoint)
            
            # 1. Walidacja nagłówka (Art-Net\0 = 8 bajtów)
            if ($Data.Length -lt 18) { continue }
            
            $HeaderBytes = $Data[0..7]
            $HeaderStr = [System.Text.Encoding]::ASCII.GetString($HeaderBytes)
            
            if ($HeaderStr -ne "Art-Net`0") { continue }
            
            # 2. Sprawdzenie OpCode (0x5000 = ArtDmx)
            # PowerShell tablice są indeksowane od 0. OpCode to bajty 8 i 9 (Little Endian)
            $OpCode = $Data[8] + ($Data[9] * 256)
            
            if ($OpCode -ne 0x5000) { continue }
            
            # 3. Parsowanie danych ArtDmx
            # Bajty 14 (SubUni) i 15 (Net) tworzą Universe (Little Endian w specyfikacji v14? Nie, ArtNet to zazwyczaj Little Endian dla OpCode, ale pola są różne.
            # Wg specyfikacji: 
            # Bytes 10-11: ProtVer (Big Endian)
            # Byte 12: Sequence
            # Byte 13: Physical
            # Byte 14: SubUni
            # Byte 15: Net
            # Universe = (Net * 256) + SubUni
            
            $Sequence = $Data[12]
            $SubUni = $Data[14]
            $Net = $Data[15]
            $Universe = ($Net * 256) + $SubUni
            
            # Length (Bytes 16-17, Big Endian)
            $Length = ($Data[16] * 256) + $Data[17]
            
            # Dane DMX zaczynają się od bajtu 18
            $DmxData = $Data[18..($Data.Length - 1)]
            
            # --- Wyświetlanie ---
            
            # Wyczyść poprzednie linie (prosta symulacja odświeżania)
            # Nie używamy Clear-Host bo miga, po prostu wypisujemy logiem
            
            $TimeStr = (Get-Date).ToString("HH:mm:ss.fff")
            Write-Host "[$TimeStr] Source: $($RemoteEndPoint.Address) | Uni: $Universe | Seq: $Sequence | Len: $Length" -ForegroundColor Yellow
            
            # Podgląd 16 kanałów
            $PreviewStr = ""
            $ValuesStr = ""
            
            $Count = [Math]::Min(16, $DmxData.Count)
            for ($i = 0; $i -lt $Count; $i++) {
                $Val = $DmxData[$i]
                $Bar = Get-Bar $Val
                
                # Kolorowanie w konsoli jest trudne w jednej linii w PS bez Write-Host -NoNewline
                # Zrobimy prosto
                $ValuesStr += "{0,3} " -f $Val
                $PreviewStr += "  $Bar "
            }
            
            Write-Host "Ch 1-16 Val: $ValuesStr" -ForegroundColor Gray
            Write-Host "Ch 1-16 Vis: $PreviewStr" -ForegroundColor Cyan
            Write-Host ("-" * 50) -ForegroundColor DarkGray
        }
        
        # Krótka pauza, aby nie zajechać CPU pętlą
        Start-Sleep -Milliseconds 1
    }
}
catch {
    Write-Host "Zatrzymano: $_" -ForegroundColor Red
}
finally {
    $UdpClient.Close()
    Write-Host "Socket zamknięty." -ForegroundColor Gray
}
