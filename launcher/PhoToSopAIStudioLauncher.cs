// PhoToSop AI Studio V4 — Native Windows WinExe Launcher (Adobe Photoshop 2024 Local)
// Compiles with /target:winexe -> ZERO black CMD/PowerShell console windows.
// - Single-instance Mutex prevents duplicate launches.
// - Cleans orphaned windowless Photoshop.exe (MainWindowHandle == 0) before launching.
// - Launches Adobe Photoshop 2024 Local + PyWebView AI Overlay via pythonw.exe.
// - Monitors Adobe Photoshop 2024 and shuts down AI Overlay cleanly on exit (0 orphan pythonw.exe).

using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows.Forms;

namespace PhoToSopAIStudio
{
    internal static class Program
    {
        private const string MutexName = @"Global\PhoToSop_AI_Studio_V4_PS2024_Mutex";
        private const string WorkspaceDir = @"D:\PhoToSop_AI_Studio";
        private const string PhotoshopExePath = @"D:\photoshop\Adobe Photoshop 2024\Photoshop.exe";
        private static readonly string LogPath = Path.Combine(WorkspaceDir, "projects", "_launcher.log");

        [DllImport("user32.dll")]
        private static extern bool SetForegroundWindow(IntPtr hWnd);

        [DllImport("user32.dll")]
        private static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        private static extern IntPtr FindWindow(string lpClassName, string lpWindowName);

        [DllImport("user32.dll")]
        private static extern bool IsIconic(IntPtr hWnd);

        private const int SW_RESTORE = 9;

        private static void Log(string level, string message)
        {
            try
            {
                string dir = Path.GetDirectoryName(LogPath);
                if (!string.IsNullOrEmpty(dir) && !Directory.Exists(dir))
                {
                    Directory.CreateDirectory(dir);
                }
                string line = string.Format(
                    "[{0}] [{1}] {2}{3}",
                    DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"),
                    level,
                    message,
                    Environment.NewLine
                );
                File.AppendAllText(LogPath, line, Encoding.UTF8);
            }
            catch
            {
                // Logging must never crash the launcher
            }
        }

        private static IntPtr FindVisiblePhotoshopWindow()
        {
            IntPtr byClass = FindWindow("Photoshop", null);
            if (byClass != IntPtr.Zero)
            {
                return byClass;
            }
            foreach (Process p in Process.GetProcessesByName("Photoshop"))
            {
                try
                {
                    if (p.MainWindowHandle != IntPtr.Zero)
                    {
                        return p.MainWindowHandle;
                    }
                }
                catch { }
            }
            return IntPtr.Zero;
        }

        private static void CleanupGhostPhotoshopProcesses()
        {
            if (FindVisiblePhotoshopWindow() != IntPtr.Zero)
            {
                return;
            }
            Process[] procs = Process.GetProcessesByName("Photoshop");
            foreach (Process p in procs)
            {
                try
                {
                    if (p.MainWindowHandle == IntPtr.Zero)
                    {
                        Log("INFO", "Cleaning windowless ghost Photoshop.exe PID=" + p.Id);
                        p.Kill();
                        p.WaitForExit(3000);
                    }
                }
                catch (Exception ex)
                {
                    Log("WARN", "Could not clean ghost Photoshop PID=" + p.Id + ": " + ex.Message);
                }
            }
        }

        private static bool EnsurePhotoshopRunning()
        {
            CleanupGhostPhotoshopProcesses();

            if (FindVisiblePhotoshopWindow() != IntPtr.Zero)
            {
                Log("INFO", "Adobe Photoshop 2024 is already running with visible window.");
                return true;
            }

            if (!File.Exists(PhotoshopExePath))
            {
                Log("ERROR", "Adobe Photoshop 2024 executable not found at: " + PhotoshopExePath);
                MessageBox.Show(
                    "Không tìm thấy Adobe Photoshop 2024 tại:\n" + PhotoshopExePath,
                    "Phó Tố Sốp AI Studio",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error
                );
                return false;
            }

            Log("INFO", "Launching Adobe Photoshop 2024 Local: " + PhotoshopExePath);
            ProcessStartInfo psi = new ProcessStartInfo
            {
                FileName = PhotoshopExePath,
                WorkingDirectory = Path.GetDirectoryName(PhotoshopExePath),
                UseShellExecute = true
            };
            Process.Start(psi);

            // Wait up to 90s for Adobe Photoshop 2024 main desktop window to initialize
            Stopwatch sw = Stopwatch.StartNew();
            while (sw.Elapsed.TotalSeconds < 90.0)
            {
                if (FindVisiblePhotoshopWindow() != IntPtr.Zero)
                {
                    Log("INFO", string.Format("Adobe Photoshop 2024 window ready in {0:F1}s.", sw.Elapsed.TotalSeconds));
                    Thread.Sleep(2000); // Allow COM LocalServer32 registration to settle
                    return true;
                }
                Thread.Sleep(500);
            }

            Log("ERROR", "Timed out waiting 90s for Adobe Photoshop 2024 main window.");
            return false;
        }

        private static string ResolvePythonW()
        {
            List<string> candidates = new List<string>();
            string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            if (!string.IsNullOrEmpty(localApp))
            {
                candidates.Add(Path.Combine(localApp, @"Python\pythoncore-3.15-64\pythonw.exe"));
                string pyRoot = Path.Combine(localApp, "Python");
                if (Directory.Exists(pyRoot))
                {
                    try
                    {
                        string[] dirs = Directory.GetDirectories(pyRoot, "pythoncore-3.*");
                        Array.Sort(dirs);
                        Array.Reverse(dirs);
                        foreach (string d in dirs)
                        {
                            candidates.Add(Path.Combine(d, "pythonw.exe"));
                        }
                    }
                    catch { }
                }
            }

            // Also scan PATH entries for pythonw.exe (skipping .venv_onnx)
            string pathEnv = Environment.GetEnvironmentVariable("PATH") ?? string.Empty;
            foreach (string rawDir in pathEnv.Split(';'))
            {
                string dir = rawDir.Trim();
                if (string.IsNullOrEmpty(dir)) continue;
                if (dir.IndexOf(".venv_onnx", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                string cand = Path.Combine(dir, "pythonw.exe");
                if (File.Exists(cand))
                {
                    candidates.Add(cand);
                }
            }

            foreach (string c in candidates)
            {
                if (File.Exists(c))
                {
                    return c;
                }
            }
            return null;
        }

        private static Process LaunchOverlayProcess(string pythonwExe)
        {
            Log("INFO", "Starting AI Overlay via pythonw.exe: " + pythonwExe);
            ProcessStartInfo psi = new ProcessStartInfo
            {
                FileName = pythonwExe,
                Arguments = "-m ps_studio.studio_overlay_app --no-launch-ps --exit-with-ps",
                WorkingDirectory = WorkspaceDir,
                UseShellExecute = false,
                CreateNoWindow = true,
                WindowStyle = ProcessWindowStyle.Hidden
            };
            psi.EnvironmentVariables["PYTHONUTF8"] = "1";
            psi.EnvironmentVariables["PYTHONIOENCODING"] = "utf-8";

            Process proc = Process.Start(psi);
            if (proc != null)
            {
                Log("INFO", "AI Overlay launched cleanly (pythonw PID=" + proc.Id + ").");
            }
            return proc;
        }

        private static void ShutdownOverlayCleanly(Process overlayProc)
        {
            if (overlayProc == null) return;
            try
            {
                if (!overlayProc.HasExited)
                {
                    Log("INFO", "Waiting up to 3s for AI Overlay PID=" + overlayProc.Id + " to exit gracefully...");
                    overlayProc.WaitForExit(3000);
                }
                if (!overlayProc.HasExited)
                {
                    Log("INFO", "Terminating remaining AI Overlay PID=" + overlayProc.Id + "...");
                    overlayProc.Kill();
                    overlayProc.WaitForExit(2000);
                }
                Log("INFO", "AI Overlay exited cleanly (0 orphan pythonw.exe).");
            }
            catch (Exception ex)
            {
                Log("WARN", "Error during AI Overlay shutdown: " + ex.Message);
            }
        }

        private static bool IsAnyPhotoshopRunning()
        {
            try
            {
                return Process.GetProcessesByName("Photoshop").Length > 0;
            }
            catch
            {
                return false;
            }
        }

        [STAThread]
        private static int Main(string[] args)
        {
            bool createdNew = false;
            using (Mutex mutex = new Mutex(true, MutexName, out createdNew))
            {
                if (!createdNew)
                {
                    // Already running -> focus Adobe Photoshop 2024 window and exit cleanly
                    IntPtr existingHwnd = FindVisiblePhotoshopWindow();
                    if (existingHwnd != IntPtr.Zero)
                    {
                        if (IsIconic(existingHwnd))
                        {
                            ShowWindow(existingHwnd, SW_RESTORE);
                        }
                        SetForegroundWindow(existingHwnd);
                    }
                    Log("INFO", "Duplicate launch prevented by Mutex; focused active session.");
                    return 0;
                }

                Log("INFO", "=== PhoToSop AI Studio V4 Launcher Started ===");

                if (!EnsurePhotoshopRunning())
                {
                    return 1;
                }

                string pythonw = ResolvePythonW();
                if (string.IsNullOrEmpty(pythonw))
                {
                    Log("ERROR", "Could not locate pythonw.exe (Python 3.15+) on system.");
                    MessageBox.Show(
                        "Không tìm thấy pythonw.exe để chạy giao diện AI Overlay.",
                        "Phó Tố Sốp AI Studio",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Error
                    );
                    return 1;
                }

                Process overlayProc = null;
                try
                {
                    overlayProc = LaunchOverlayProcess(pythonw);

                    // Monitor Photoshop 2024 lifecycle; when PS closes -> shut down AI Overlay cleanly
                    while (IsAnyPhotoshopRunning())
                    {
                        Thread.Sleep(1000);
                    }

                    Log("INFO", "Adobe Photoshop 2024 closed. Shutting down AI Overlay...");
                    ShutdownOverlayCleanly(overlayProc);
                    Log("INFO", "=== PhoToSop AI Studio V4 Launcher Exited Cleanly ===");
                    return 0;
                }
                catch (Exception ex)
                {
                    Log("ERROR", "Launcher fatal error: " + ex.ToString());
                    ShutdownOverlayCleanly(overlayProc);
                    return 1;
                }
                finally
                {
                    if (overlayProc != null)
                    {
                        try { overlayProc.Dispose(); } catch { }
                    }
                }
            }
        }
    }
}
