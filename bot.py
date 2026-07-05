"""
9Router - ZemAGrav (Python + Playwright)

Bot untuk menambahkan akun Google secara bulk ke Antigravity Provider pada tools 9Router.
Dikonversi dari bot.js (Puppeteer) ke Python (Playwright) dengan CLI Dashboard.

Usage:
    pip install playwright rich
    playwright install chromium
    python bot.py

Pastikan file akun.txt berisi daftar akun format: email:password (satu akun per baris).
"""

import asyncio
import os
import time
from playwright.async_api import async_playwright
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.layout import Layout
from rich.text import Text
from rich import box

# ==================== KONFIGURASI ====================
TARGET_URL = "http://localhost:20128/"
AKUN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "akun.txt")
ROUTER_PASSWORD = "123456"
DELAY_BETWEEN_ACCOUNTS = 0.5

# ==================== SELECTORS ====================
ROUTER_PASSWORD_SELECTOR = 'input[placeholder="Enter password"]'
ROUTER_LOGIN_SELECTOR = 'button[type="submit"]'
PROVIDER_SELECTOR = (
    'body > div.flex.h-screen.w-full.overflow-hidden.bg-bg '
    '> div.hidden.lg\\:flex > aside > nav > a:nth-child(2)'
)
ANTIGRAVITY_SELECTOR = (
    'body > div.flex.h-screen.w-full.overflow-hidden.bg-bg '
    '> main > div.flex-1.overflow-y-auto.custom-scrollbar.p-6.lg\\:p-10 '
    '> div > div > div:nth-child(2) '
    '> div.grid.grid-cols-1.gap-3.sm\\:grid-cols-2.sm\\:gap-4.lg\\:grid-cols-3.xl\\:grid-cols-4 '
    '> a:nth-child(2) > div > div > div.flex.min-w-0.items-center.gap-3 '
    '> div.min-w-0 > h3'
)
ADD_SELECTOR = (
    'body > div.flex.h-screen.w-full.overflow-hidden.bg-bg '
    '> main > div.flex-1.overflow-y-auto.custom-scrollbar.p-6.lg\\:p-10 '
    '> div > div > div:nth-child(3) '
    '> div.mt-4.grid.grid-cols-1.gap-2.sm\\:flex > button'
)
CONFIRM_SELECTOR = (
    'body > div.flex.h-screen.w-full.overflow-hidden.bg-bg '
    '> main > div.flex-1.overflow-y-auto.custom-scrollbar.p-6.lg\\:p-10 '
    '> div > div > div.fixed.inset-0.z-50.flex.items-center.justify-center.p-4 '
    '> div.relative.w-full.bg-surface.border.border-border-subtle.rounded-\\[14px\\]'
    '.shadow-\\[var\\(--shadow-elev\\)\\].fade-in.max-w-sm '
    '> div.flex.items-center.justify-end.gap-3.p-6.border-t.border-border-subtle '
    '> button.inline-flex.items-center.justify-center.gap-2.font-semibold.transition-all'
    '.duration-150.ease-out.cursor-pointer.active\\:scale-\\[0\\.97\\]'
    '.disabled\\:opacity-50.disabled\\:cursor-not-allowed.disabled\\:active\\:scale-100'
    '.bg-red-500.hover\\:bg-red-600.text-white.shadow-sm'
    '.disabled\\:bg-surface-3.disabled\\:text-text-muted.h-9.px-4.text-sm.rounded-\\[10px\\]'
)
EMAIL_SELECTOR = "#identifierId"
EMAIL_NEXT_SELECTOR = "#identifierNext > div > button > span"
PASSWORD_SELECTOR = "#password > div.aCsJod.oJeWuf > div > div.Xb9hP > input"
PASSWORD_NEXT_SELECTOR = "#passwordNext > div > button > div.VfPpkd-RLmnJb"
GOOGLE_SIGN_IN_SELECTOR = "span:text-is('Sign in')"

# ==================== CONSOLE ====================
console = Console()


# ==================== DASHBOARD STATE ====================
class Dashboard:
    def __init__(self):
        self.current = 0
        self.total = 0
        self.email = "-"
        self.status = "Idle"
        self.success = 0
        self.failed = 0
        self.start_time = 0
        self.step_log = []

    def init(self, total):
        self.total = total
        self.start_time = time.time()

    def update(self, current, email, status, step=""):
        self.current = current
        self.email = email
        self.status = status
        if step:
            self.step_log.append(f"  [{self.current}/{self.total}] {step}")
            if len(self.step_log) > 12:
                self.step_log = self.step_log[-12:]

    def mark_success(self):
        self.success += 1

    def mark_failed(self):
        self.failed += 1

    def elapsed(self):
        return time.time() - self.start_time

    def build_layout(self):
        # Header
        header = Text()
        header.append("  9ROUTER AUTO ADD ACCOUNT", style="bold cyan")

        # Progress bar
        pct = (self.current / self.total * 100) if self.total > 0 else 0
        bar_width = 40
        filled = int(bar_width * self.current / self.total) if self.total > 0 else 0
        bar = "█" * filled + "░" * (bar_width - filled)

        progress_text = Text()
        progress_text.append(f"  {bar} ", style="bold")
        progress_text.append(f"{pct:.1f}%", style="bold green" if pct == 100 else "bold yellow")
        progress_text.append(f"  ({self.current}/{self.total})", style="dim")

        # Stats table
        stats = Table(show_header=False, box=None, padding=(0, 2), expand=True)
        stats.add_column("Key", style="bold white")
        stats.add_column("Value", style="bold")
        stats.add_column("Key2", style="bold white")
        stats.add_column("Value2", style="bold")

        status_style = "bold green" if "successful" in self.status.lower() else (
            "bold red" if "failed" in self.status.lower() or "error" in self.status.lower() else "bold cyan"
        )
        elapsed_str = f"{self.elapsed():.0f}s"

        stats.add_row(
            "Email:", Text(self.email, style="bold yellow"),
            "Status:", Text(self.status, style=status_style),
        )
        stats.add_row(
            "Success:", Text(str(self.success), style="bold green"),
            "Failed:", Text(str(self.failed), style="bold red"),
        )
        stats.add_row(
            "Elapsed:", Text(elapsed_str, style="bold white"),
            "Remaining:", Text(str(self.total - self.current), style="bold magenta"),
        )

        # Step log
        log_text = Text()
        if self.step_log:
            for entry in self.step_log[-10:]:
                log_text.append(entry + "\n", style="dim white")
        else:
            log_text.append("  Waiting...\n", style="dim")

        # Compose panels
        progress_panel = Panel(progress_text, title="[bold blue]Progress[/bold blue]", border_style="blue", box=box.ROUNDED)
        stats_panel = Panel(stats, title="[bold blue]Statistics[/bold blue]", border_style="blue", box=box.ROUNDED)
        log_panel = Panel(log_text, title="[bold blue]Activity Log[/bold blue]", border_style="blue", box=box.ROUNDED)

        layout = Layout()
        layout.split_column(
            Layout(header, size=3),
            Layout(progress_panel, size=3),
            Layout(stats_panel, size=5),
            Layout(log_panel),
        )
        return layout


dashboard = Dashboard()


# ==================== HELPER FUNCTIONS ====================

def read_accounts():
    if not os.path.exists(AKUN_FILE):
        console.print(f"[bold red]ERROR:[/bold red] File '{AKUN_FILE}' not found!")
        return []

    with open(AKUN_FILE, "r", encoding="utf-8") as f:
        content = f.read().strip()

    if not content:
        return []

    accounts = []
    for line in content.split("\n"):
        line = line.strip()
        if ":" in line:
            parts = line.split(":", 1)
            email = parts[0].strip()
            password = parts[1].strip()
            if email and password:
                accounts.append({"email": email, "password": password, "raw": line})
    return accounts


def remove_account(raw_line):
    if not os.path.exists(AKUN_FILE):
        return
    with open(AKUN_FILE, "r", encoding="utf-8") as f:
        content = f.read()
    lines = [line for line in content.split("\n") if line.strip() != raw_line]
    with open(AKUN_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ==================== LOGIN FUNCTION ====================

async def login_account(account, index, total):
    email = account["email"]
    password = account["password"]

    dashboard.update(index + 1, email, "Launching browser...", "Launching browser")

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--start-maximized", "--disable-extensions", "--no-first-run", "--disable-infobars"],
        )
        context = await browser.new_context(no_viewport=True)
        page = await context.new_page()

        try:
            dashboard.update(index + 1, email, "Navigating...", "Navigating to 9Router")
            await page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=30000)

            dashboard.update(index + 1, email, "Logging in to 9Router", "Entering password")
            await page.wait_for_selector(ROUTER_PASSWORD_SELECTOR, timeout=10000)
            await page.fill(ROUTER_PASSWORD_SELECTOR, ROUTER_PASSWORD)

            dashboard.update(index + 1, email, "Logging in to 9Router", "Clicking Login")
            await page.wait_for_selector(ROUTER_LOGIN_SELECTOR, timeout=10000)
            await page.click(ROUTER_LOGIN_SELECTOR)

            dashboard.update(index + 1, email, "Loading dashboard", "Waiting for dashboard")
            await asyncio.sleep(1)

            dashboard.update(index + 1, email, "Navigating to Provider", "Clicking Provider")
            await page.wait_for_selector(PROVIDER_SELECTOR, timeout=10000)
            await page.click(PROVIDER_SELECTOR)

            dashboard.update(index + 1, email, "Opening Antigravity", "Clicking Antigravity")
            await page.wait_for_selector(ANTIGRAVITY_SELECTOR, timeout=10000)
            await page.click(ANTIGRAVITY_SELECTOR)

            dashboard.update(index + 1, email, "Adding account", "Clicking Add")
            await page.wait_for_selector(ADD_SELECTOR, timeout=10000)
            await page.click(ADD_SELECTOR)

            dashboard.update(index + 1, email, "Confirming", "Clicking I Understand, Continue")
            await page.wait_for_selector(CONFIRM_SELECTOR, timeout=10000)
            await page.click(CONFIRM_SELECTOR)

            dashboard.update(index + 1, email, "Waiting for Google Login", "Waiting for new tab")
            await asyncio.sleep(1)

            pages = context.pages
            new_tab = pages[-1]
            await new_tab.bring_to_front()

            dashboard.update(index + 1, email, "Google Login", f"Typing email: {email}")
            await new_tab.wait_for_selector(EMAIL_SELECTOR, timeout=15000)
            await new_tab.fill(EMAIL_SELECTOR, email)

            dashboard.update(index + 1, email, "Google Login", "Clicking Next (email)")
            await new_tab.wait_for_selector(EMAIL_NEXT_SELECTOR, timeout=10000)
            await new_tab.click(EMAIL_NEXT_SELECTOR)

            dashboard.update(index + 1, email, "Google Login", "Waiting for password field")
            await new_tab.wait_for_selector(PASSWORD_SELECTOR, state="visible", timeout=15000)
            await new_tab.fill(PASSWORD_SELECTOR, password)

            dashboard.update(index + 1, email, "Google Login", "Clicking Next (password)")
            await new_tab.wait_for_selector(PASSWORD_NEXT_SELECTOR, timeout=10000)
            await new_tab.click(PASSWORD_NEXT_SELECTOR)

            dashboard.update(index + 1, email, "Google Login", "Clicking Sign in")
            await new_tab.wait_for_selector(GOOGLE_SIGN_IN_SELECTOR, state="visible", timeout=15000)
            await asyncio.sleep(0.5)
            await new_tab.click(GOOGLE_SIGN_IN_SELECTOR)

            dashboard.update(index + 1, email, "Completing OAuth", "Waiting for OAuth to complete")
            await asyncio.sleep(1)

            dashboard.mark_success()
            dashboard.update(index + 1, email, "Successful", "Account added successfully!")

            remove_account(account["raw"])

        except Exception as e:
            dashboard.mark_failed()
            dashboard.update(index + 1, email, "Failed", f"ERROR: {str(e)[:60]}")
            raise
        finally:
            await asyncio.sleep(1)
            await browser.close()


# ==================== MAIN ====================

async def main():
    accounts = read_accounts()
    total = len(accounts)

    if total == 0:
        console.print("[bold red]No accounts found in akun.txt![/bold red]")
        console.print("[dim]Format: email:password (one account per line)[/dim]")
        return

    dashboard.init(total)

    with Live(dashboard.build_layout(), console=console, refresh_per_second=10, screen=True) as live:
        for i, account in enumerate(accounts):
            dashboard.update(i + 1, account["email"], "Processing...", "Starting new account")

            try:
                await login_account(account, i, total)
            except Exception as e:
                dashboard.update(i + 1, account["email"], "Failed", f"Skipping: {str(e)[:50]}")

            live.update(dashboard.build_layout())

            if i < total - 1:
                await asyncio.sleep(DELAY_BETWEEN_ACCOUNTS)

        # Final screen
        elapsed = dashboard.elapsed()
        final = Table(show_header=False, box=box.DOUBLE_EDGE, border_style="green", padding=(1, 3))
        final.add_column("Key", style="bold white")
        final.add_column("Value", style="bold")
        final.add_row("  Status:", Text("ALL DONE", style="bold green"))
        final.add_row("  Total:", Text(str(total), style="bold cyan"))
        final.add_row("  Success:", Text(str(dashboard.success), style="bold green"))
        final.add_row("  Failed:", Text(str(dashboard.failed), style="bold red"))
        final.add_row("  Time:", Text(f"{elapsed:.1f}s", style="bold yellow"))
        console.print(Panel(final, title="[bold green]  COMPLETE  [/bold green]", border_style="green", box=box.DOUBLE_EDGE))


if __name__ == "__main__":
    asyncio.run(main())
