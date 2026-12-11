#include <windows.h>
#include <shellapi.h>
#include <algorithm>
#include <string>
#include <vector>
#include "game_log.h"
#include "host.h"
#include "host_internal.hpp"

namespace host {

unsigned long start_again(void *hwnd, const std::vector<std::wstring> &drop, const std::vector<std::wstring> &add, const char *who)
{
    int n = 0;
    wchar_t **argv = CommandLineToArgvW(GetCommandLineW(), &n), exe[MAX_PATH];
    GetModuleFileNameW(nullptr, exe, MAX_PATH);
    std::wstring cmd = arg_text(exe), next;
    bool has_next = false; // a test's --input-next A|B|...: the new copy plays --input A (and --input-next B|...)
    for (int i = 1; argv && i + 1 < n; i++)
        if (std::wstring(argv[i]) == L"--input-next") next = argv[i + 1], has_next = true;
    for (int i = 1; argv && i < n; i++) {
        std::wstring a = argv[i];
        bool dropped = std::any_of(drop.begin(), drop.end(), [&a](const std::wstring &d) {
            return !d.empty() && d.back() == L'*' ? a.rfind(d.substr(0, d.size() - 1), 0) == 0 : a == d;
        });
        if (has_next && (a == L"--input" || a == L"--input-next")) dropped = true;
        if (dropped) {
            i++; // and its value
            continue;
        }
        cmd += L" " + arg_text(a);
    }
    LocalFree(argv);
    if (has_next) {
        size_t bar = next.find(L'|');
        cmd += L" --input " + arg_text(next.substr(0, bar));
        if (bar != std::wstring::npos) cmd += L" --input-next " + arg_text(next.substr(bar + 1));
    }
    for (const std::wstring &a : add) cmd += L" " + arg_text(a);
    std::wstring pid = std::to_wstring(GetCurrentProcessId());
    SetEnvironmentVariableW(L"PORT_RESUME_WAIT", pid.c_str()); // the child inherits it
    STARTUPINFOW si{};
    si.cb = sizeof si;
    PROCESS_INFORMATION pi{};
    BOOL ok = CreateProcessW(nullptr, cmd.data(), nullptr, nullptr, FALSE, 0, nullptr, nullptr, &si, &pi);
    DWORD err = GetLastError();
    SetEnvironmentVariableW(L"PORT_RESUME_WAIT", nullptr);
    if (!ok) {
        game_log_line("%s: could not start the game again (error %lu)", who, err);
        return 0;
    }
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    game_log_line("%s: started process %lu", who, pi.dwProcessId);
    if (hwnd) PostMessageW(static_cast<HWND>(hwnd), WM_CLOSE, 0, 0); // none: the console ends this run itself
    return pi.dwProcessId;
}

} // namespace host
