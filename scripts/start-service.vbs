' Starts the local translation service without a console window.
' Uses .venv\Scripts\pythonw.exe when it exists, otherwise pythonw.exe from PATH.
Set fso = CreateObject("Scripting.FileSystemObject")
root = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = root & "\service"
pythonw = root & "\.venv\Scripts\pythonw.exe"
If Not fso.FileExists(pythonw) Then pythonw = "pythonw.exe"
sh.Run """" & pythonw & """ """ & root & "\service\server.py""", 0, False
