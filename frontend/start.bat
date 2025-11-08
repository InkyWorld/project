@echo off
echo Installing dependencies...
call npm install
echo.
echo Starting Frontend Server...
echo Server will be available at http://localhost:8080
echo.
call npm start
pause

