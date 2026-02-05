import argparse
from datetime import datetime
from typing import Iterable

import dns.resolver
import tkinter as tk
from tkinter import ttk
from tkinter import filedialog


DEFAULT_TYPES: tuple[str, ...] = ("A", "AAAA", "CNAME", "MX", "NS", "TXT", "SOA", "SRV")


def query_records(domain: str, record_types: Iterable[str]) -> dict[str, list[str]]:
    resolver = dns.resolver.Resolver()
    results: dict[str, list[str]] = {}
    for rtype in record_types:
        try:
            answers = resolver.resolve(domain, rtype)
        except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.resolver.NoNameservers):
            continue
        except dns.exception.DNSException as exc:
            results.setdefault("ERRORS", []).append(f"{rtype}: {exc}")
            continue
        results[rtype] = [str(rdata) for rdata in answers]
    return results


def run_cli(args: list[str]) -> None:
    parser = argparse.ArgumentParser(description="Simple DNS lookup utility.")
    parser.add_argument("domain", help="Domain to look up, e.g. example.com")
    parser.add_argument(
        "-t",
        "--type",
        action="append",
        dest="types",
        help="Record type to query (repeatable). Default: common types.",
    )
    parsed = parser.parse_args(args)

    record_types = tuple(t.upper() for t in parsed.types) if parsed.types else DEFAULT_TYPES
    results = query_records(parsed.domain, record_types)
    render_results(results, record_types, output=print)


def render_results(
    results: dict[str, list[str]],
    record_types: Iterable[str],
    output,
) -> None:
    if not results:
        output("No records found.")
        return

    for rtype in record_types:
        if rtype not in results:
            continue
        output(f"{rtype}:")
        for value in results[rtype]:
            output(f"  {value}")

    if "ERRORS" in results:
        output("Errors:")
        for value in results["ERRORS"]:
            output(f"  {value}")


def run_gui() -> None:
    root = tk.Tk()
    root.title("DNS Lookup")
    root.geometry("1024x700")
    root.minsize(720, 480)

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill="both", expand=True)

    header = ttk.Label(frame, text="DNS Lookup Utility", font=("Segoe UI", 14, "bold"))
    header.pack(anchor="w")

    input_row = ttk.Frame(frame)
    input_row.pack(fill="x", pady=(12, 8))

    ttk.Label(input_row, text="Domain:").pack(side="left")
    domain_var = tk.StringVar()
    domain_entry = ttk.Entry(input_row, textvariable=domain_var)
    domain_entry.pack(side="left", fill="x", expand=True, padx=(8, 8))
    domain_var.set("google.com")

    type_var = tk.StringVar(value="All")
    ttk.Label(input_row, text="Record Type:").pack(side="left")
    type_choices = ("All",) + DEFAULT_TYPES
    type_combo = ttk.Combobox(
        input_row,
        textvariable=type_var,
        values=type_choices,
        width=12,
        state="readonly",
    )
    type_combo.pack(side="left", padx=(8, 0))

    include_www_var = tk.BooleanVar(value=False)
    include_www = ttk.Checkbutton(
        input_row, text="Scan WWW", variable=include_www_var
    )
    include_www.pack(side="left", padx=(12, 0))

    output_frame = ttk.Frame(frame)
    output_frame.pack(fill="both", expand=True, pady=(0, 8))

    output_scroll_y = ttk.Scrollbar(
        output_frame, orient="vertical", command=lambda *args: output_box.yview(*args)
    )
    output_scroll_y.pack(side="right", fill="y")

    output_box = tk.Text(output_frame, height=18, wrap="none")
    output_box.pack(side="left", fill="both", expand=True)
    output_box.configure(yscrollcommand=output_scroll_y.set)

    output_box.tag_configure("domain", font=("Segoe UI", 12, "bold"))
    output_box.tag_configure("rtype", font=("Segoe UI", 10, "bold"))

    def append_output(text: str, tag: str | None = None) -> None:
        if tag:
            output_box.insert("end", text + "\n", tag)
        else:
            output_box.insert("end", text + "\n")
        output_box.see("end")

    def on_lookup() -> None:
        output_box.delete("1.0", "end")
        domain = domain_var.get().strip()
        if not domain:
            append_output("Enter a domain name.")
            return
        selected = type_var.get().strip().upper()
        record_types = DEFAULT_TYPES if selected in ("", "ALL") else (selected,)
        domains = [domain]
        if include_www_var.get() and not domain.lower().startswith("www."):
            domains.append(f"www.{domain}")

        for idx, target in enumerate(domains):
            if idx:
                append_output("")
            append_output(f"Domain: {target}", tag="domain")
            results = query_records(target, record_types)
            if not results:
                append_output("No records found.")
                continue

            for rtype in record_types:
                if rtype not in results:
                    continue
                append_output(f"{rtype}:", tag="rtype")
                for value in results[rtype]:
                    append_output(f"  {value}")

            if "ERRORS" in results:
                append_output("Errors:", tag="rtype")
                for value in results["ERRORS"]:
                    append_output(f"  {value}")

        last_scanned_var.set(
            f"Last Scanned: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    lookup_btn = ttk.Button(input_row, text="Run Lookup", command=on_lookup)
    lookup_btn.pack(side="left", padx=(12, 0))

    clear_btn = ttk.Button(
        input_row, text="Clear Log", command=lambda: output_box.delete("1.0", "end")
    )
    clear_btn.pack(side="left", padx=(8, 0))

    style = ttk.Style(root)
    default_theme = style.theme_use()

    def apply_theme(is_dark: bool) -> None:
        if is_dark:
            style.theme_use("clam")
            bg = "#1e1e1e"
            fg = "#e6e6e6"
            entry_bg = "#2b2b2b"
            output_bg = "#121212"
            hover_bg = "#2a2a2a"
            hover_fg = "#e6e6e6"
        else:
            style.theme_use(default_theme)
            bg = "#f5f5f5"
            fg = "#111111"
            entry_bg = "#ffffff"
            output_bg = "#ffffff"
            hover_bg = "#dddddd"
            hover_fg = "#111111"

        root.configure(bg=bg)
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TCheckbutton", background=bg, foreground=fg)
        style.configure("TButton", background=bg, foreground=fg)
        style.map(
            "TButton",
            background=[("active", hover_bg)],
            foreground=[("active", hover_fg)],
        )
        style.configure("TEntry", fieldbackground=entry_bg, foreground=fg)
        style.configure(
            "TCombobox",
            fieldbackground=entry_bg,
            background=bg,
            foreground=fg,
            arrowcolor=fg,
        )
        style.map(
            "TCheckbutton",
            background=[("active", hover_bg)],
            foreground=[("active", hover_fg)],
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", entry_bg)],
            foreground=[("readonly", fg)],
            background=[("readonly", bg)],
        )
        output_box.configure(
            background=output_bg,
            foreground=fg,
            insertbackground=fg,
        )

    bottom_row = ttk.Frame(frame)
    bottom_row.pack(fill="x")

    dark_mode_var = tk.BooleanVar(value=True)

    def on_dark_mode_toggle() -> None:
        apply_theme(dark_mode_var.get())

    def on_save() -> None:
        contents = output_box.get("1.0", "end-1c")
        if not contents.strip():
            return
        path = filedialog.asksaveasfilename(
            title="Save Output",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not path:
            return
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(contents)

    save_btn = ttk.Button(bottom_row, text="Save", command=on_save)
    save_btn.pack(side="left")

    last_scanned_var = tk.StringVar(value="Last Scanned: -")
    last_scanned = ttk.Label(bottom_row, textvariable=last_scanned_var)
    last_scanned.pack(side="left", padx=(12, 0))

    dark_mode = ttk.Checkbutton(
        bottom_row, text="Dark Mode", variable=dark_mode_var, command=on_dark_mode_toggle
    )
    dark_mode.pack(side="right")

    apply_theme(True)
    domain_entry.focus()
    root.bind("<Return>", lambda _event: on_lookup())
    root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode.")
    args, remaining = parser.parse_known_args()
    if args.cli:
        run_cli(remaining)
    else:
        run_gui()


if __name__ == "__main__":
    main()
