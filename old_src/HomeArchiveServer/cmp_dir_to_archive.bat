@echo off
echo SOURCE ROOT: %~1
echo DIR TO TEST: %~2

ls -g "E:\Weiss Memories\%~2" | sed -re "s/ +/\t/g" | grep -v "inventory.json" | gawk '{print $8, $4}' | sort > C:\dev\ScanningProject\temp\archive_cmp.txt
ls -g "%~1\%~2" | sed -re "s/ +/\t/g" | grep -v "inventory.json" | gawk '{print $8, $4}' | sort > C:\dev\ScanningProject\temp\source_cmp.txt

echo.
echo COUNT IN ARCHIVE:
wc -l C:\dev\ScanningProject\temp\archive_cmp.txt
echo.
echo COUNT IN SOURCE:
wc -l C:\dev\ScanningProject\temp\source_cmp.txt

echo.
diff --report-identical-files \temp\source_cmp.txt C:\dev\ScanningProject\temp\archive_cmp.txt