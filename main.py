"""Tkinter GUI: AI-Driven Personalized Email Campaign Optimization.
Run this file from Python 3.14 IDLE (F5) after importing schema.sql in phpMyAdmin.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import database
import ai_engine
import campaign
import analytics

BG = "#eef2f7"
NAVY = "#263b5e"

root = tk.Tk()
root.title("AI-Driven Personalized Email Campaign Optimization")
root.geometry("1000x720")
root.configure(bg=BG)

header = tk.Label(root, text="AI-Driven Personalized Email Campaign Optimization",
                  font=("Arial", 18, "bold"), bg=NAVY, fg="white", pady=14)
header.pack(fill="x")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=14, pady=14)

customer_tab = tk.Frame(notebook, bg=BG)
campaign_tab = tk.Frame(notebook, bg=BG)
email_tab = tk.Frame(notebook, bg=BG)
analytics_tab = tk.Frame(notebook, bg=BG)
notebook.add(customer_tab, text="Customers")
notebook.add(campaign_tab, text="Campaigns")
notebook.add(email_tab, text="Personalize Email")
notebook.add(analytics_tab, text="Analytics")


def field(parent, label, row, col, width=28, default=""):
    tk.Label(parent, text=label, bg=BG, anchor="w").grid(row=row, column=col, padx=8, pady=6, sticky="w")
    entry = tk.Entry(parent, width=width)
    entry.grid(row=row, column=col + 1, padx=8, pady=6, sticky="w")
    if default:
        entry.insert(0, default)
    return entry

# Customer tab
customer_box = tk.LabelFrame(customer_tab, text="Add Customer", bg=BG, padx=12, pady=12)
customer_box.pack(fill="x", padx=15, pady=15)
name_e = field(customer_box, "Name", 0, 0)
email_e = field(customer_box, "Email", 0, 2)
interest_e = field(customer_box, "Interest", 1, 0, default="technology")
history_e = field(customer_box, "Purchase history", 1, 2, default="")
hour_e = field(customer_box, "Preferred hour (0-23)", 2, 0, default="10")

customer_tree = ttk.Treeview(customer_tab, columns=("id", "name", "email", "interest", "history", "hour"), show="headings", height=12)
for col, title, width in [("id", "ID", 50), ("name", "Name", 130), ("email", "Email", 210), ("interest", "Interest", 130), ("history", "Purchase History", 180), ("hour", "Hour", 70)]:
    customer_tree.heading(col, text=title); customer_tree.column(col, width=width)
customer_tree.pack(fill="both", expand=True, padx=15, pady=8)


def refresh_customers():
    for item in customer_tree.get_children(): customer_tree.delete(item)
    for c in database.get_customers():
        customer_tree.insert("", "end", values=(c["customer_id"], c["name"], c["email"], c["interests"], c["purchase_history"], c["preferred_hour"]))


def add_customer_action():
    name, email, interest, history = name_e.get().strip(), email_e.get().strip(), interest_e.get().strip(), history_e.get().strip()
    try:
        hour = int(hour_e.get())
        if not name or not email or not interest: raise ValueError("Name, email and interest are required.")
        if not 0 <= hour <= 23: raise ValueError("Hour must be from 0 to 23.")
        if "@" not in email or "." not in email.split("@")[-1]: raise ValueError("Enter a valid email address.")
        database.add_customer(name, email, interest, history, hour)
        refresh_customers()
        messagebox.showinfo("Success", "Customer saved in MySQL.")
        for e in (name_e, email_e, interest_e, history_e): e.delete(0, tk.END)
    except Exception as exc: messagebox.showerror("Could not add customer", str(exc))

tk.Button(customer_box, text="Add Customer", command=add_customer_action, bg="#287a57", fg="white", padx=12).grid(row=2, column=2, padx=8, pady=8)
tk.Button(customer_box, text="Refresh List", command=lambda: safe_call(refresh_customers), bg="#355c9a", fg="white", padx=12).grid(row=2, column=3, padx=8, pady=8)

# Campaign tab
campaign_box = tk.LabelFrame(campaign_tab, text="Create campaign variants", bg=BG, padx=12, pady=12)
campaign_box.pack(fill="x", padx=15, pady=15)
campaign_name_e = field(campaign_box, "Campaign name", 0, 0, width=35, default="Customer Interest Campaign")
content_label = tk.Label(campaign_box, text="Email body template", bg=BG)
content_label.grid(row=1, column=0, padx=8, pady=6, sticky="nw")
content_t = tk.Text(campaign_box, width=70, height=7)
content_t.grid(row=1, column=1, columnspan=3, padx=8, pady=6, sticky="w")
content_t.insert("1.0", "Hello customer,\nWe have selected products based on your interests.\nExplore our collection today.\nThank you, Email Campaign Team")

campaign_tree = ttk.Treeview(campaign_tab, columns=("id", "name", "variant", "subject"), show="headings", height=12)
for col, title, width in [("id", "ID", 60), ("name", "Campaign", 260), ("variant", "Variant", 90), ("subject", "Subject", 450)]:
    campaign_tree.heading(col, text=title); campaign_tree.column(col, width=width)
campaign_tree.pack(fill="both", expand=True, padx=15, pady=8)


def refresh_campaigns():
    for item in campaign_tree.get_children(): campaign_tree.delete(item)
    for c in database.get_campaigns():
        campaign_tree.insert("", "end", values=(c["campaign_id"], c["campaign_name"], c["variant"], c["subject_line"]))


def create_variants_action():
    try:
        name = campaign_name_e.get().strip()
        body = content_t.get("1.0", tk.END).strip()
        if not name or not body: raise ValueError("Campaign name and email body are required.")
        ids = campaign.create_campaign_with_variants(name, body)
        refresh_campaigns()
        messagebox.showinfo("Campaign created", f"Created {len(ids)} subject variants (A-D) in MySQL.\nIDs: {ids}")
    except Exception as exc: messagebox.showerror("Campaign error", str(exc))

tk.Button(campaign_box, text="Create 4 Subject Variants", command=create_variants_action, bg="#8b4ca5", fg="white", padx=12).grid(row=2, column=1, padx=8, pady=8, sticky="w")
tk.Button(campaign_box, text="Refresh Campaigns", command=lambda: safe_call(refresh_campaigns), bg="#355c9a", fg="white", padx=12).grid(row=2, column=2, padx=8, pady=8, sticky="w")

# Personalize tab
email_box = tk.LabelFrame(email_tab, text="Prepare personalized email", bg=BG, padx=12, pady=12)
email_box.pack(fill="x", padx=15, pady=15)
tk.Label(email_box, text="Select customer", bg=BG).grid(row=0, column=0, padx=8, pady=8)
customer_combo = ttk.Combobox(email_box, width=48, state="readonly")
customer_combo.grid(row=0, column=1, padx=8, pady=8)
tk.Label(email_box, text="Select campaign", bg=BG).grid(row=1, column=0, padx=8, pady=8)
campaign_combo = ttk.Combobox(email_box, width=48, state="readonly")
campaign_combo.grid(row=1, column=1, padx=8, pady=8)
email_output = tk.Text(email_tab, width=100, height=20, wrap="word")
email_output.pack(fill="both", expand=True, padx=15, pady=8)


def refresh_combos():
    customers = database.get_customers(); campaigns = database.get_campaigns()
    customer_combo["values"] = [f"{c['customer_id']} | {c['name']} | {c['email']}" for c in customers]
    campaign_combo["values"] = [f"{c['campaign_id']} | {c['campaign_name']} | Variant {c['variant']}" for c in campaigns]


def prepare_email_action():
    try:
        customers = database.get_customers(); campaigns = database.get_campaigns()
        ci, pi = customer_combo.current(), campaign_combo.current()
        if ci < 0 or pi < 0: raise ValueError("Select a customer and campaign first.")
        result = campaign.prepare_personalized_email(customers[ci], campaigns[pi])
        email_output.config(state="normal"); email_output.delete("1.0", tk.END)
        email_output.insert(tk.END, f"Log ID: {result['log_id']}\nSubject: {result['subject']}\nSubject heuristic score: {result['scores'][0][0]}/100\nRecommended product: {result['product']}\nSuggested send hour: {result['hour']}:00\n\n{result['body']}\n\nAll subject variants and scores:\n")
        for score, subject in result["scores"]: email_output.insert(tk.END, f"{score}/100 - {subject}\n")
        email_output.config(state="disabled")
    except Exception as exc: messagebox.showerror("Personalization error", str(exc))

def simulate_event_action(event):
    try:
        log_id = simpledialog.askinteger("Track event", f"Enter email log ID to mark as {event}:")
        if log_id:
            database.update_event(log_id, event)
            messagebox.showinfo("Updated", f"Log {log_id} marked {event}.")
    except Exception as exc: messagebox.showerror("Tracking error", str(exc))

# Import simpledialog explicitly (avoids relying on tkinter submodule side effects)
from tkinter import simpledialog

tk.Button(email_box, text="Refresh selections", command=lambda: safe_call(refresh_combos), bg="#355c9a", fg="white").grid(row=2, column=0, padx=8, pady=8)
tk.Button(email_box, text="Generate + Save Log", command=prepare_email_action, bg="#e67e22", fg="white", padx=12).grid(row=2, column=1, padx=8, pady=8, sticky="w")
track_frame = tk.Frame(email_tab, bg=BG); track_frame.pack(pady=5)
for event in ("opened", "clicked", "converted"):
    tk.Button(track_frame, text=f"Mark {event}", command=lambda ev=event: simulate_event_action(ev), bg="#596579", fg="white").pack(side="left", padx=5)

# Analytics tab
analytics_text = tk.Text(analytics_tab, width=100, height=22, wrap="word")
analytics_text.pack(fill="both", expand=True, padx=15, pady=15)

def refresh_analytics():
    overall, campaigns_data, recent = database.get_analytics()
    total, opens, clicks, conversions = overall["total"], overall["opens"], overall["clicks"], overall["conversions"]
    def pct(n, d): return round(n * 100 / d, 2) if d else 0
    analytics_text.config(state="normal"); analytics_text.delete("1.0", tk.END)
    analytics_text.insert(tk.END, "CAMPAIGN PERFORMANCE\n\n")
    analytics_text.insert(tk.END, f"Total email logs: {total}\nOpen rate: {pct(opens,total)}%\nCTR: {pct(clicks,total)}%\nConversion rate: {pct(conversions,total)}%\n\nCAMPAIGN BREAKDOWN\n")
    for c in campaigns_data:
        analytics_text.insert(tk.END, f"{c['campaign_id']} | {c['campaign_name']} | Variant {c['variant']} | logs={c['total']} | opens={pct(c['opens'],c['total'])}% | clicks={pct(c['clicks'],c['total'])}% | conversions={pct(c['conversions'],c['total'])}%\n")
    analytics_text.insert(tk.END, "\nRECENT LOGS\n")
    for r in recent:
        analytics_text.insert(tk.END, f"Log {r['log_id']} | Customer {r['customer_id']} | Campaign {r['campaign_id']} | {r['status']} | open={r['opened']} click={r['clicked']} conversion={r['converted']}\n")
    analytics_text.config(state="disabled")


def safe_call(func):
    try: func()
    except Exception as exc: messagebox.showerror("Operation failed", f"{exc}\n\nCheck that WAMP/MySQL is running and schema.sql has been imported.")

tk.Button(analytics_tab, text="Refresh KPI Dashboard", command=lambda: safe_call(refresh_analytics), bg="#287a57", fg="white", padx=12).pack(pady=5)
tk.Button(analytics_tab, text="Show Chart", command=lambda: safe_call(analytics.show_dashboard), bg="#355c9a", fg="white", padx=12).pack(pady=5)

footer = tk.Label(root, text="Python 3.14 | Tkinter | MySQL | Explainable personalization | Demo tracking", bg=NAVY, fg="white", pady=8)
footer.pack(fill="x", side="bottom")

# Initial database loads are guarded so the UI still opens if WAMP is not running.
root.after(300, lambda: safe_call(refresh_customers))
root.after(400, lambda: safe_call(refresh_campaigns))
root.after(500, lambda: safe_call(refresh_combos))
root.mainloop()
