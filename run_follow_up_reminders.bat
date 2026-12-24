
@echo off
cd /d E:\MiDE-Software

E:\MiDE-Software\venv\Scripts\python.exe manage.py send_follow_up_reminders >> follow_up_reminder_log.txt 2>&1
