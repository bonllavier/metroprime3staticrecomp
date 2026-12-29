# Builds the RM3E01 port from the base translation (DEVELOPING.md). -Qa adds the private test tools and
# -Public removes them; without either, the build folder keeps its current choice (off in a new one).
param([int]$Jobs = 4, [switch]$Qa, [switch]$Public)
$ErrorActionPreference = 'Stop'
if ($Qa -and $Public) { throw 'Use -Qa or -Public, not both.' }
$taskRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Push-Location $taskRoot
$taskOldPath = $env:PATH
try {
    # The pinned CMake and Ninja of Prepare-PortableTools.ps1 win over whatever PATH has.
    $taskTools = Join-Path $taskRoot 'recomp/.tools/portable-tools'
    $env:PATH = (Join-Path $taskTools 'CMake/bin') + ';' + (Join-Path $taskTools 'Ninja') + ';' + $env:PATH
    foreach ($taskInput in @(
            @('recomp/.tools/portable-tools/llvm-mingw/bin/clang++.exe', 'run Launcher\Prepare-PortableTools.ps1 (DEVELOPING.md, section 3)'),
            @('recomp/.tools/portable-tools/Ninja/ninja.exe', 'run Launcher\Prepare-PortableTools.ps1 (DEVELOPING.md, section 3)'),
            @('recomp/.tools/dotnet/dotnet.exe', 'install the .NET 8 SDK there (DEVELOPING.md, section 3)'),
            @('recomp/.tools/disc-extraction-rm3e01/files/RSO/Rev2 Production/selfile.sel', 'extract your disc and run setup_workspace.ps1 (DEVELOPING.md, section 4)'),
            @('recomp/input/RM3E01_00/main.dol', 'run setup_workspace.ps1 -Extraction (DEVELOPING.md, section 4)'),
            @('decomp/config/RM3E01_00/symbols.txt', 'run setup_workspace.ps1 (DEVELOPING.md, section 4)'),
            @('recomp/generated/RM3E01_00_conservative/base_translation_output.json', 'translate main.dol (DEVELOPING.md, section 5)'))) {
        if (-not (Test-Path -LiteralPath $taskInput[0])) { throw "Missing $($taskInput[0]): $($taskInput[1])." }
    }
    python -B recomp/tools/link_generated.py
    if ($LASTEXITCODE -ne 0) { throw 'Could not link third_party/WiiCompiled/generated' }
    python -B recomp/tools/fetch_rcheevos.py
    if ($LASTEXITCODE -ne 0) { Write-Warning 'rcheevos could not be fetched; building WITHOUT RetroAchievements.' }
    $taskNod = Join-Path $taskRoot 'recomp/.tools/nod-source'
    $taskNodLibrary = Join-Path $taskNod 'target/x86_64-pc-windows-gnu/release/libnod.a'
    if (-not (Test-Path -LiteralPath $taskNodLibrary)) {
        throw 'Pinned nod archive missing; run recomp/tools/build_nod_ffi.ps1 first.'
    }
    # An archive without compressors links fine and then fails on .rvz, .wia and .gcz images.
    $taskNodFeatures = Join-Path $taskNod 'target/x86_64-pc-windows-gnu/release/libnod.features.txt'
    if (-not (Test-Path -LiteralPath $taskNodFeatures) -or (Get-Content -LiteralPath $taskNodFeatures -Raw) -notmatch 'compress-zstd') {
        throw 'The nod archive has no compressors; run recomp/tools/build_nod_ffi.ps1.'
    }
    $taskNodCommit = (& git -C $taskNod rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0 -or $taskNodCommit -ne '6a54b418e541ce5eeb364399116afd6e47b817bb') {
        throw 'Unexpected nod source revision'
    }
    $taskNodChanges = & git -C $taskNod status --porcelain
    if ($LASTEXITCODE -ne 0 -or $taskNodChanges) { throw 'Pinned nod source is modified' }
    & recomp/.tools/dotnet/dotnet.exe build recomp/third_party/WiiCompiled/translator/src/Translator.Cli/Translator.Cli.csproj -c Release --nologo --no-incremental
    if ($LASTEXITCODE -ne 0) { throw 'Prime shard translator build failed' }
    & recomp/.tools/dotnet/dotnet.exe build recomp/tools/RsoRuntimeTranslator/RsoRuntimeTranslator.csproj -c Release --nologo --no-incremental
    if ($LASTEXITCODE -ne 0) { throw 'Prime RSO translator build failed' }
    & recomp/.tools/dotnet/dotnet.exe recomp/tools/RsoRuntimeTranslator/bin/Release/net8.0/RsoRuntimeTranslator.dll --self-test-relocations
    if ($LASTEXITCODE -ne 0) { throw 'Prime RSO relocated instruction tests failed' }
    $taskModules = @((Get-Content -LiteralPath 'recomp/config/RM3E01_00/rso_modules.json' -Raw | ConvertFrom-Json).modules)
    foreach ($taskModule in @($taskModules | ForEach-Object { $_.name })) {
        python -B recomp/tools/convert_rso_to_rel_probe.py "recomp/.tools/disc-extraction-rm3e01/files/RSO/Rev2 Production/RSO_$taskModule.rso" "recomp/.tools/rso-rel/$taskModule.synthetic.rel"
        if ($LASTEXITCODE -ne 0) { throw "Prime $taskModule analysis image conversion failed" }
        python -B recomp/tools/prepare_prime_rso_translation.py --module $taskModule
        if ($LASTEXITCODE -ne 0) { throw "Prime $taskModule manifest validation failed" }
        & recomp/.tools/dotnet/dotnet.exe recomp/tools/RsoRuntimeTranslator/bin/Release/net8.0/RsoRuntimeTranslator.dll `
            "recomp/.tools/rso-runtime/$taskModule/input.json" "recomp/.tools/rso-runtime/$taskModule/functions"
        if ($LASTEXITCODE -ne 0) { throw "Prime $taskModule translation failed" }
        python -B recomp/tools/verify_rso_rel_probe.py "recomp/.tools/disc-extraction-rm3e01/files/RSO/Rev2 Production/RSO_$taskModule.rso" `
            "recomp/.tools/rso-rel/$taskModule.synthetic.rel" "recomp/.tools/rso-runtime/$taskModule/functions/relocated_module.bin" `
            --output "recomp/.tools/rso-runtime/$taskModule/nominal_relocations.json"
        if ($LASTEXITCODE -ne 0) { throw "Prime $taskModule independent relocation verification failed" }
        python -B recomp/tools/emit_prime_rso_registry.py --module $taskModule
        if ($LASTEXITCODE -ne 0) { throw "Prime $taskModule registry validation failed" }
    }
    # CMake links every module listed here (name,descriptor symbol).
    $taskModuleSpecs = ($taskModules | ForEach-Object { '    "' + $_.name + ',' + $_.symbol + '"' }) -join "`n"
    $taskModuleList = "set(MKW_PRIME_RSO_MODULE_SPECS`n$taskModuleSpecs)`n"
    $taskModuleListPath = 'recomp/.tools/rso-runtime/modules.cmake'
    if (-not (Test-Path -LiteralPath $taskModuleListPath) -or (Get-Content -LiteralPath $taskModuleListPath -Raw) -ne $taskModuleList) {
        [IO.File]::WriteAllText((Join-Path $taskRoot $taskModuleListPath), $taskModuleList)
    }
    python -B recomp/tools/audit_prime_rso_address_taken.py --output recomp/.tools/rso-runtime/address_taken_coverage.json
    if ($LASTEXITCODE -ne 0) { throw 'Prime RSO address-taken entry coverage failed' }
    foreach ($taskRepair in @('800E01F0','80420444','8019804C','8042B530','80423190','80423EF8',
            '8040D9D8','8040F98C','80414E20','80415CB8','804167CC','80419848',
            '80425B10','80427A34','804280AC') + @((Get-Content -LiteralPath 'recomp/config/RM3E01_00/dol_jump_tables.json' -Raw | ConvertFrom-Json).repair_functions)) {
        & recomp/.tools/dotnet/dotnet.exe recomp/tools/RsoRuntimeTranslator/bin/Release/net8.0/RsoRuntimeTranslator.dll `
            --dol-repair . $taskRepair recomp/.tools/dol-runtime-repairs
        if ($LASTEXITCODE -ne 0) { throw "Prime DOL switch repair $taskRepair translation failed" }
    }
    python -B recomp/tools/prepare_prime_runtime_hooks.py
    if ($LASTEXITCODE -ne 0) { throw 'Runtime overlay verification failed' }
    python -B recomp/tools/audit_prime_dol_switches.py --strict
    if ($LASTEXITCODE -ne 0) { throw 'DOL switch audit failed' }
    # Fold the pipelines this machine has recorded into the shipped seed
    # (portable recipes only; see recomp/docs/tirones_shaders_referencias.md).
    python -B recomp/tools/prime_pipeline_seed.py merge
    if ($LASTEXITCODE -ne 0) { throw 'Pipeline seed merge failed' }
    # Initial data sections (data_sections_init.cpp and its blobs): without them the link has no InitializeDataSections.
    # Only when missing: an existing copy is the output for this same main.dol, and rewriting it rebuilds its objects.
    $taskGenerated = 'recomp/generated/RM3E01_00_conservative'
    if (@('data_sections_init.cpp', 'data_sections_init_blobs.S', 'data_sections_init_blobs', 'guest_symbol_table.cpp' |
            Where-Object { -not (Test-Path -LiteralPath "$taskGenerated/$_") }).Count) {
        & recomp/.tools/dotnet/dotnet.exe recomp/third_party/WiiCompiled/translator/src/Translator.Cli/bin/Release/net8.0/Translator.Cli.dll generate-data-init `
            --project recomp/config/RM3E01_00/project_full_conservative.yml
        if ($LASTEXITCODE -ne 0) { throw 'Data section blob generation failed' }
    }
    # Post-passes over the frozen base translation (recomp/docs/rendimiento_cpu_pendiente.md, punto 1,
    # validated in play 19-21/11/2026). MP3_CTX_FLUSH_ELISION=off|elide|verify and
    # MP3_PROVEN_RAM_ACCESSES=on|off override them, as in build_prime_runtime.sh.
    $ctxFlushElision = if ($env:MP3_CTX_FLUSH_ELISION) { $env:MP3_CTX_FLUSH_ELISION } else { 'elide' }
    $provenRamAccesses = if ($env:MP3_PROVEN_RAM_ACCESSES) { $env:MP3_PROVEN_RAM_ACCESSES } else { 'on' }
    # C4 (reloads of r1/r2/r13-r31 after direct calls): elide since the verify build played 26/11/2026 with no mismatches.
    $nonvolatileReloads = if ($env:MP3_NONVOLATILE_RELOAD_ELISION) { $env:MP3_NONVOLATILE_RELOAD_ELISION } else { 'elide' }
    & recomp/.tools/dotnet/dotnet.exe recomp/third_party/WiiCompiled/translator/src/Translator.Cli/bin/Release/net8.0/Translator.Cli.dll emit-build-shards `
        --project recomp/config/RM3E01_00/project_full_conservative.yml `
        --base-metadata recomp/generated/RM3E01_00_conservative/runtime_hooks/base_translation_output.json `
        --base-functions-dir recomp/generated/RM3E01_00_conservative `
        --native-source-dir recomp/third_party/WiiCompiled/runtime/src `
        --ctx-flush-elision $ctxFlushElision `
        --proven-ram-accesses $provenRamAccesses `
        --nonvolatile-reload-elision $nonvolatileReloads `
        --out recomp/generated/RM3E01_00_conservative/build_shards
    if ($LASTEXITCODE -ne 0) { throw 'Runtime shard emission failed' }
    $taskBuild = 'recomp/build/RM3E01_00_runtime_link_probe'
    $taskCppWinRt = "$taskBuild/dependencies/cppwinrt"
    if (-not (Test-Path -LiteralPath "$taskCppWinRt/winrt/base.h")) {
        & (Join-Path $taskRoot 'recomp/third_party/WiiCompiled/Launcher/Prepare-Dependencies.ps1') `
            -Destination (Join-Path $taskRoot "$taskBuild/dependencies") -CppWinRtOnly
    }
    # CMake needs forward slashes: a backslash in a cached path is an escape sequence in the files it writes.
    $taskSlashRoot = $taskRoot.Replace('\', '/')
    $taskConfigure = @('-S', 'recomp/third_party/WiiCompiled/runtime', '-B', $taskBuild,
        '-DMKW_GAME_PROFILE_RM3E01_00=ON',
        "-DMKW_PRIME_NOD_SOURCE_DIR=$taskSlashRoot/recomp/.tools/nod-source",
        "-DMKW_PRIME_RSO_DIR=$taskSlashRoot/recomp/.tools/rso-runtime/rhbm",
        "-DMKW_CPPWINRT_INCLUDE_DIR=$taskSlashRoot/$taskCppWinRt",
        '-DCMAKE_C_FLAGS_RELEASE=-O3 -DNDEBUG', '-DCMAKE_SUPPRESS_REGENERATION=ON')
    if ($Qa) { $taskConfigure += '-DMKW_PRIME_QA_TOOLS=ON' }
    if ($Public) { $taskConfigure += '-DMKW_PRIME_QA_TOOLS=OFF' }
    # The toolchain and the Aurora packages are fixed when the folder is first configured. They are not passed
    # again: a compiler path spelled differently makes CMake discard the whole cache.
    if (-not (Test-Path -LiteralPath "$taskBuild/build.ninja")) {
        $taskSlashTools = "$taskSlashRoot/recomp/.tools/portable-tools"
        $taskMingw = "$taskSlashTools/llvm-mingw/bin"
        $taskConfigure += @('-G', 'Ninja', "-DCMAKE_MAKE_PROGRAM=$taskSlashTools/Ninja/ninja.exe", '-DCMAKE_BUILD_TYPE=Release',
            "-DCMAKE_C_COMPILER=$taskMingw/clang.exe", "-DCMAKE_CXX_COMPILER=$taskMingw/clang++.exe",
            "-DCMAKE_ASM_COMPILER=$taskMingw/clang.exe", "-DCMAKE_LINKER=$taskMingw/ld.lld.exe",
            "-DCMAKE_RC_COMPILER=$taskMingw/windres.exe", '-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG',
            '-DAURORA_DAWN_PROVIDER=package', '-DAURORA_DAWN_LINKAGE=shared',
            '-DAURORA_SDL3_PROVIDER=package', '-DAURORA_SDL3_LINKAGE=shared', '-DAURORA_SDL3_LIBUSB=OFF',
            '-DAURORA_NOD_PROVIDER=package', '-DAURORA_NOD_LINKAGE=static',
            '-DAURORA_ENABLE_DVD=OFF', '-DAURORA_ENABLE_CARD=OFF', '-DAURORA_ENABLE_GX=ON', '-DAURORA_CACHE_USE_ZSTD=ON')
    }
    # Folders configured by earlier versions of this script cached tool paths with backslashes, and CMake cannot
    # read back the CMakeRCCompiler.cmake it writes from them. Rewrite those paths and drop that file.
    $taskCache = Join-Path $taskRoot "$taskBuild/CMakeCache.txt"
    if (Test-Path -LiteralPath $taskCache) {
        $taskCacheText = [IO.File]::ReadAllText($taskCache)
        $taskCacheFixed = [regex]::Replace($taskCacheText, '(?m)^CMAKE_(RC_COMPILER|MAKE_PROGRAM):[^\r\n]*',
            { param($taskMatch) $taskMatch.Value.Replace([char]92, [char]47) })
        if ($taskCacheFixed -cne $taskCacheText) { [IO.File]::WriteAllText($taskCache, $taskCacheFixed) }
        Get-ChildItem -Path (Join-Path $taskRoot "$taskBuild/CMakeFiles/*/CMakeRCCompiler.cmake") |
            Where-Object { [IO.File]::ReadAllText($_.FullName).Contains([string][char]92) } | Remove-Item
    }
    # Reconfigure explicitly: a backwards host-clock adjustment can make changed
    # CMake inputs appear older than the already generated build graph.
    cmake @taskConfigure
    if ($LASTEXITCODE -ne 0) { throw 'Prime runtime graph configuration failed' }
    $taskBuildRoot = (Resolve-Path 'recomp/build/RM3E01_00_runtime_link_probe').Path
    foreach ($taskObjectTarget in @('mkw_runtime_common', 'mkw_prime_rso')) {
        $taskObjectRoot = Join-Path $taskBuildRoot "CMakeFiles/$taskObjectTarget.dir"
        if (Test-Path -LiteralPath $taskObjectRoot) {
            $taskFutureObjects = @(Get-ChildItem -LiteralPath $taskObjectRoot -Recurse -File -Filter '*.obj' |
                Where-Object { $_.LastWriteTimeUtc -gt [DateTime]::UtcNow.AddSeconds(2) })
            foreach ($taskObject in $taskFutureObjects) {
                $taskResolvedObject = (Resolve-Path -LiteralPath $taskObject.FullName).Path
                if (-not $taskResolvedObject.StartsWith($taskBuildRoot + '\', [StringComparison]::OrdinalIgnoreCase)) {
                    throw 'Refusing to invalidate an object outside the intended build directory'
                }
                Remove-Item -LiteralPath $taskResolvedObject
            }
            if ($taskFutureObjects.Count) { Write-Output "Invalidated $($taskFutureObjects.Count) future-dated objects in $taskObjectTarget after host clock change." }
        }
    }
    cmake --build recomp/build/RM3E01_00_runtime_link_probe --target WiiCompiled --parallel $Jobs
    if ($LASTEXITCODE -ne 0) { throw 'Runtime build failed' }
    python -B recomp/tools/repair_prime_clock_metadata.py
    if ($LASTEXITCODE -ne 0) { throw 'Post-build clock metadata verification failed' }
    python -B recomp/tools/install_runtime_defaults.py $taskBuild
    if ($LASTEXITCODE -ne 0) { throw 'Start-up screens or default configuration failed' }
    Write-Output "built: $taskBuild\Corruption_3 PC.exe"
} finally {
    $env:PATH = $taskOldPath
    Pop-Location
}
