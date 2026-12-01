param(
    [string]$BaseUrl = "http://localhost:8080"
)

function Test-Endpoint {
    param(
        [string]$Name,
        [string]$Url,
        [int]$ExpectedStatus,
        [string]$Token = ""
    )
    $headers = @{}
    if ($Token -ne "") {
        $headers["Authorization"] = "Bearer $Token"
    }
    try {
        $resp = Invoke-WebRequest -Uri $Url -Headers $headers -Method Get -UseBasicParsing
        $status = [int]$resp.StatusCode
    } catch {
        $status = [int]$_.Exception.Response.StatusCode.value__
    }

    if ($status -eq $ExpectedStatus) {
        Write-Host "[PASS] $Name -> $status" -ForegroundColor Green
    } else {
        Write-Host "[FAIL] $Name -> got $status (expected $ExpectedStatus)" -ForegroundColor Red
    }
}

$javaExe = "java"
if (Test-Path "C:\Users\aungm\.jdks\ms-21.0.12.1\bin\java.exe") {
    $javaExe = "C:\Users\aungm\.jdks\ms-21.0.12.1\bin\java.exe"
}

$userToken = (& $javaExe "$PSScriptRoot\GenToken.java" "alice" "USER").Trim()
$adminToken = (& $javaExe "$PSScriptRoot\GenToken.java" "boss" "ADMIN").Trim()

Write-Host "=== Testing $BaseUrl ==="
Test-Endpoint "No token -> 401" "$BaseUrl/api/products" 401
Test-Endpoint "Invalid token -> 401" "$BaseUrl/api/products" 401 "bad.token.here"
Test-Endpoint "USER token /api/products?keyword=ford&minPrice=50 -> 200" "$BaseUrl/api/products?keyword=ford&minPrice=50" 200 $userToken
Test-Endpoint "USER token /api/products/admin-only -> 403" "$BaseUrl/api/products/admin-only" 403 $userToken
Test-Endpoint "ADMIN token /api/products/admin-only -> 200" "$BaseUrl/api/products/admin-only" 200 $adminToken
Test-Endpoint "Owner alice -> /owners/alice -> 200" "$BaseUrl/api/products/owners/alice" 200 $userToken
Test-Endpoint "Owner alice -> /owners/bob -> 403" "$BaseUrl/api/products/owners/bob" 403 $userToken
