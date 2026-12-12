@echo off
rem Double-click on the worker laptop: update the worker repo, then start the IED worker.
git -C C:\cfdwork\ied-worker\repo pull -q --rebase origin main
powershell -ExecutionPolicy Bypass -File C:\cfdwork\ied-worker\repo\system\start_worker.ps1
pause
