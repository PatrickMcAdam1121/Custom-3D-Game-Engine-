"""
Create a Windows installer for the 3D Game Engine
"""

import os
import subprocess
from pathlib import Path

def create_nsis_installer():
    """Create NSIS installer script"""
    
    nsis_script = """
; 3D Game Engine Installer
; Generated installer script

!define APPNAME "3D Game Engine"
!define COMPANYNAME "Custom Engine Studios"
!define DESCRIPTION "Advanced GPU-accelerated 3D Game Engine"
!define VERSIONMAJOR 1
!define VERSIONMINOR 0
!define VERSIONBUILD 0

!define HELPURL "https://github.com/yourusername/3d-game-engine"
!define UPDATEURL "https://github.com/yourusername/3d-game-engine/releases"
!define ABOUTURL "https://github.com/yourusername/3d-game-engine"

!define INSTALLSIZE 150000  ; Size in KB (approximately 150MB)

RequestExecutionLevel admin
InstallDir "$PROGRAMFILES\\${APPNAME}"
Name "${APPNAME}"
Icon "engine_icon.ico"
outFile "3D_Game_Engine_Installer.exe"

!include LogicLib.nsh

page directory
page instfiles

!macro VerifyUserIsAdmin
UserInfo::GetAccountType
pop $0
${If} $0 != "admin"
    messageBox mb_iconstop "Administrator rights required!"
    setErrorLevel 740
    quit
${EndIf}
!macroend

function .onInit
    setShellVarContext all
    !insertmacro VerifyUserIsAdmin
functionEnd

section "install"
    setOutPath $INSTDIR
    
    ; Copy all files
    file /r "dist\\3D_Game_Engine\\*"
    
    ; Create desktop shortcut
    createShortCut "$DESKTOP\\${APPNAME}.lnk" "$INSTDIR\\3D_Game_Engine.exe" "" "$INSTDIR\\3D_Game_Engine.exe"
    
    ; Create start menu shortcuts
    createDirectory "$SMPROGRAMS\\${APPNAME}"
    createShortCut "$SMPROGRAMS\\${APPNAME}\\${APPNAME}.lnk" "$INSTDIR\\3D_Game_Engine.exe" "" "$INSTDIR\\3D_Game_Engine.exe"
    createShortCut "$SMPROGRAMS\\${APPNAME}\\Uninstall.lnk" "$INSTDIR\\uninstall.exe"
    createShortCut "$SMPROGRAMS\\${APPNAME}\\README.lnk" "$INSTDIR\\README.txt"
    
    ; Registry information for add/remove programs
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "DisplayName" "${APPNAME}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "UninstallString" "$INSTDIR\\uninstall.exe"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "QuietUninstallString" "$INSTDIR\\uninstall.exe /S"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "InstallLocation" "$INSTDIR"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "DisplayIcon" "$INSTDIR\\3D_Game_Engine.exe"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "Publisher" "${COMPANYNAME}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "HelpLink" "${HELPURL}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "URLUpdateInfo" "${UPDATEURL}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "URLInfoAbout" "${ABOUTURL}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "DisplayVersion" "${VERSIONMAJOR}.${VERSIONMINOR}.${VERSIONBUILD}"
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "VersionMajor" ${VERSIONMAJOR}
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "VersionMinor" ${VERSIONMINOR}
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "NoModify" 1
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "NoRepair" 1
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" "EstimatedSize" ${INSTALLSIZE}
    
    ; Create uninstaller
    writeUninstaller "$INSTDIR\\uninstall.exe"
    
    ; Register file associations
    writeRegStr HKCR ".engine" "" "3DGameEngine.Project"
    writeRegStr HKCR "3DGameEngine.Project" "" "3D Game Engine Project"
    writeRegStr HKCR "3DGameEngine.Project\\DefaultIcon" "" "$INSTDIR\\3D_Game_Engine.exe"
    writeRegStr HKCR "3DGameEngine.Project\\shell\\open\\command" "" '"$INSTDIR\\3D_Game_Engine.exe" "%1"'
    
sectionEnd

section "uninstall"
    ; Remove files
    delete "$INSTDIR\\*.*"
    rmDir /r "$INSTDIR"
    
    ; Remove shortcuts
    delete "$DESKTOP\\${APPNAME}.lnk"
    rmDir /r "$SMPROGRAMS\\${APPNAME}"
    
    ; Remove registry entries
    deleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}"
    deleteRegKey HKCR ".engine"
    deleteRegKey HKCR "3DGameEngine.Project"
    
sectionEnd
"""
    
    with open("installer.nsi", "w") as f:
        f.write(nsis_script)
    
    print("NSIS installer script created: installer.nsi")
    print("\nTo build the installer:")
    print("1. Install NSIS (https://nsis.sourceforge.io/)")
    print("2. Right-click installer.nsi and select 'Compile NSIS Script'")
    print("3. This will create 3D_Game_Engine_Installer.exe")

def create_distribution_options():
    """Create multiple distribution options"""
    
    print("Creating distribution package options...")
    
    # Option 1: Portable zip
    print("1. Portable ZIP package")
    print("   - No installation required")
    print("   - Extract and run")
    print("   - File: 3D_Game_Engine_Standalone.zip")
    
    # Option 2: Windows installer  
    print("\n2. Windows Installer (.exe)")
    print("   - Professional installation")
    print("   - Start menu shortcuts")
    print("   - Add/Remove programs entry")
    
    create_nsis_installer()
    
    # Option 3: Microsoft Store package (advanced)
    msix_info = """
3. Microsoft Store Package (Advanced)
   - For distribution through Microsoft Store
   - Requires developer account
   - Uses MSIX packaging
   
   To create MSIX package:
   1. Install Windows SDK
   2. Use MakeAppx.exe tool
   3. Sign with certificate
"""
    print(msix_info)

def main():
    print("3D Game Engine - Distribution Package Creator")
    print("="*50)
    
    if not os.path.exists("dist/3D_Game_Engine"):
        print("Error: Built engine not found!")
        print("Please run build_executable.py first")
        return
    
    create_distribution_options()
    
    print("\n" + "="*50)
    print("DISTRIBUTION OPTIONS CREATED")
    print("="*50)
    print("Your engine can now be distributed as:")
    print("1. Portable ZIP (ready)")
    print("2. Windows Installer (script created)")
    print("3. Microsoft Store package (instructions provided)")

if __name__ == "__main__":
    main()