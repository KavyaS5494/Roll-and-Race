import tkinter as tk
from tkinter import messagebox
import random, json, os
from datetime import datetime

# ---------------------------
# Utility Functions
# ---------------------------
def shade_color(hex_color, percent):
    hex_color = hex_color.strip("#")
    rgb = [int(hex_color[i:i+2],16) for i in (0,2,4)]
    new_rgb = [max(0,min(255,int(c+(percent/100)*255))) for c in rgb]
    return f"#{new_rgb[0]:02x}{new_rgb[1]:02x}{new_rgb[2]:02x}"

def styled_button(master, text, cmd, color, fg="black", width=14, height=2, font_size=13):
    btn = tk.Button(master, text=text, command=cmd, bg=color, fg=fg,
                    font=("Arial", font_size, "bold"), width=width, height=height,
                    relief="flat", bd=0)
    def on_enter(e): btn["bg"] = shade_color(color, -15)
    def on_leave(e): btn["bg"] = color
    btn.bind("<Enter>", on_enter); btn.bind("<Leave>", on_leave)
    return btn

# ---------------------------
# Save / Load
# ---------------------------
HISTORY_FILE = "game_history.json"
RATINGS_FILE = "game_ratings.json"

def save_history(entry):
    data = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE,"r") as f:
            try: data=json.load(f)
            except: data=[]
    data.append(entry)
    with open(HISTORY_FILE,"w") as f: json.dump(data,f,indent=2)

def save_rating(rating):
    data=[]
    if os.path.exists(RATINGS_FILE):
        with open(RATINGS_FILE,"r") as f:
            try: data=json.load(f)
            except: data=[]
    data.append({"rating":rating,"time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    with open(RATINGS_FILE,"w") as f: json.dump(data,f,indent=2)

# ---------------------------
# Game Variables
# ---------------------------
scores = {}
current_players = []
player_labels = []
player_buttons = []
game_state = {}
score_bars = []
target_score = 30
current_turn = 0
players_entries = []

# ---------------------------
# Game Functions
# ---------------------------
def player_roll(player):
    global current_turn
    idx = current_players.index(player)
    highlight_current(idx)

    die1, die2 = random.randint(1,6), random.randint(1,6)
    total = die1 + die2
    scores[player] += total
    game_state[player] = total
    player_labels[idx].config(text=f"{player} rolled: 🎲{die1} + 🎲{die2} = {total} | Total: {scores[player]}")

    # Bonus points
    if scores[player] % 10 == 0:
        scores[player] += 5
        messagebox.showinfo("🏁 Bonus!", f"{player} landed on a bonus square! +5 points")

    update_progress()
    check_winner()

    # Next turn
    current_turn = (current_turn +1) % len(current_players)
    highlight_current(current_turn)

    # Computer auto-roll
    if "Computer" in current_players and current_players[current_turn]=="Computer":
        root.after(700, lambda: player_roll("Computer"))

def highlight_current(idx):
    for i,lbl in enumerate(player_labels):
        lbl.config(bg=bg_color if i!=idx else "#fff59d")
    for i,btn in enumerate(player_buttons):
        if current_players[i]!="Computer" and btn:
            btn.config(bg="#4da6ff" if i!=idx else "#82cfff")

def check_winner():
    for player, score in scores.items():
        if score >= target_score:
            idx = current_players.index(player)
            flash_winner(idx)
            messagebox.showinfo("🎉 Winner!", f"{player} wins with {score} points!")
            save_history({"winner":player,"scores":scores,"time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
            show_ratings()
            back_to_home()
            return

def update_progress():
    for idx, player in enumerate(current_players):
        prog = min(scores[player]/target_score*100,100)
        score_bars[idx].config(width=int(prog*6))

def flash_winner(idx,count=0):
    colors=["#81c784","#fbc02d","#ff8a65"]
    if count<6:
        player_labels[idx].config(bg=colors[count%3])
        root.after(300, lambda: flash_winner(idx,count+1))
    else: player_labels[idx].config(bg=bg_color)

def show_ratings():
    win=tk.Toplevel(root)
    win.title("⭐ Rate the Game")
    win.geometry("400x200")
    win.configure(bg="#f0f8ff")
    tk.Label(win,text="Please rate this game:",font=("Arial",16,"bold"),bg="#f0f8ff").pack(pady=10)
    stars_frame=tk.Frame(win,bg="#f0f8ff"); stars_frame.pack(pady=10)
    selected_rating=tk.IntVar(value=0); star_buttons=[]
    def update_stars(rating):
        selected_rating.set(rating)
        for i,btn in enumerate(star_buttons,start=1):
            btn.config(text="⭐" if i<=rating else "☆", fg="gold" if i<=rating else "black")
    for i in range(1,6):
        btn=tk.Button(stars_frame,text="☆",font=("Arial",24),bd=0,command=lambda i=i:update_stars(i))
        btn.pack(side="left",padx=5); star_buttons.append(btn)
    def submit_rating():
        r=selected_rating.get() or 5; save_rating(r)
        messagebox.showinfo("✅ Thank you!", f"You rated this game {r} stars."); win.destroy()
    styled_button(win,"Submit Rating",submit_rating,"#28a745",fg="white",width=16,height=2,font_size=13).pack(pady=15)

def back_to_home():
    for w in main_frame.winfo_children(): w.destroy()
    build_home()

def restart_game():
    global scores, current_turn
    scores = {}
    current_turn = 0
    back_to_home()

def start_game(num):
    global current_players,scores,player_labels,score_bars,current_turn,player_buttons
    current_players,scores,player_labels,score_bars,player_buttons=[],{},[],[],[]
    for ent in players_entries:
        name=ent.get().strip() or f"Player {len(current_players)+1}"
        current_players.append(name); scores[name]=0
    if num==1: current_players.append("Computer"); scores["Computer"]=0

    for w in main_frame.winfo_children(): w.destroy()

    tk.Label(main_frame,text=f"First to {target_score} wins",font=("Arial",15,"bold"),bg=bg_color).pack(pady=15)

    # Players
    players_frame=tk.Frame(main_frame,bg=bg_color); players_frame.pack(pady=10)
    for name in current_players:
        frame=tk.Frame(players_frame,bg=bg_color); frame.pack(pady=12,fill="x")
        lbl=tk.Label(frame,text=f"{name} has not rolled yet",bg=bg_color,font=("Arial",14)); lbl.pack(side="left",padx=10)
        player_labels.append(lbl)
        bar=tk.Frame(frame,bg="#4db6ac",height=20,width=0); bar.pack(side="bottom",fill="x",expand=True,padx=10,pady=5)
        score_bars.append(bar)
        if name!="Computer":
            btn=styled_button(frame,f"🎲 Roll ({name})",lambda n=name: player_roll(n),"#4da6ff",fg="white",width=16,height=2,font_size=13)
            btn.pack(side="right",padx=10)
            player_buttons.append(btn)
        else:
            player_buttons.append(None)
    current_turn=0
    highlight_current(current_turn)

def setup_players(num):
    for w in main_frame.winfo_children(): w.destroy()
    global players_entries,target_score
    players_entries=[]
    tk.Label(main_frame,text="Enter Player Names",font=("Arial",18,"bold"),bg=bg_color).pack(pady=10)
    for i in range(num):
        tk.Label(main_frame,text=f"Player {i+1} Name:",font=("Arial",14),bg=bg_color).pack()
        ent=tk.Entry(main_frame,font=("Arial",14),width=22); ent.pack(pady=5)
        players_entries.append(ent)
    tk.Label(main_frame,text="Target Score:",font=("Arial",14),bg=bg_color).pack(pady=5)
    target_var=tk.StringVar(value="30"); tk.Entry(main_frame,textvariable=target_var,font=("Arial",14),width=6).pack()
    def save_and_start():
        global target_score
        try: target_score=int(target_var.get())
        except: target_score=30
        start_game(num)
    styled_button(main_frame,"Start Game",save_and_start,"#28a745",fg="white",width=16,height=2,font_size=14).pack(pady=20)

# ---------------------------
# Menu Functions
# ---------------------------
def show_leaderboard():
    if not os.path.exists(HISTORY_FILE):
        messagebox.showinfo("Leaderboard", "No history available yet!")
        return
    with open(HISTORY_FILE,"r") as f:
        try: data=json.load(f)
        except: data=[]
    if not data:
        messagebox.showinfo("Leaderboard","No history available yet!")
        return
    sorted_data = sorted(data, key=lambda x: max(x["scores"].values()), reverse=True)
    win = tk.Toplevel(root)
    win.title("🏆 Leaderboard")
    win.geometry("500x400")
    win.configure(bg="#f0f8ff")
    tk.Label(win,text="🏆 Leaderboard 🏆",font=("Arial",18,"bold"),bg="#f0f8ff").pack(pady=10)
    for idx, entry in enumerate(sorted_data[:10], start=1):
        scores_str = ", ".join([f"{p}:{s}" for p,s in entry["scores"].items()])
        tk.Label(win,text=f"{idx}. {entry['winner']} | Scores: {scores_str} | {entry['time']}",
                 font=("Arial",12),bg="#f0f8ff").pack(anchor="w", padx=20, pady=3)

def show_history():
    if not os.path.exists(HISTORY_FILE):
        messagebox.showinfo("History", "No history available yet!")
        return
    with open(HISTORY_FILE,"r") as f:
        try: data=json.load(f)
        except: data=[]
    if not data:
        messagebox.showinfo("History","No history available yet!")
        return

    win = tk.Toplevel(root)
    win.title("📜 Game History")
    win.geometry("600x450")
    win.configure(bg="#f0f8ff")

    tk.Label(win, text="📜 Game History 📜",
             font=("Arial", 18, "bold"),
             bg="#f0f8ff").pack(pady=10)

    for idx, entry in enumerate(data[::-1], start=1):
        frame = tk.Frame(win, bg="#f0f8ff")
        frame.pack(anchor="w", padx=15, pady=5, fill="x")

        # Game header
        tk.Label(frame,
                 text=f"Game {idx} | {entry['time']} | Players: {len(entry['scores'])}",
                 font=("Arial", 13, "bold"),
                 bg="#f0f8ff", fg="#1a237e").pack(anchor="w")

        # Show each player's score (highlight winner)
        for player, score in entry["scores"].items():
            color = "green" if player == entry["winner"] else "black"
            font_style = ("Arial", 12, "bold") if player == entry["winner"] else ("Arial", 12)
            tk.Label(frame,
                     text=f"   {player}: {score}",
                     font=font_style,
                     fg=color,
                     bg="#f0f8ff").pack(anchor="w")

def save_and_exit():
    if messagebox.askyesno("Exit","Do you want to save and exit the game?"):
        root.destroy()

# ---------------------------
# Home Screen
# ---------------------------
def build_home():
    for w in main_frame.winfo_children(): w.destroy()
    starter = tk.Frame(main_frame, bg=bg_color)
    starter.pack()
    tk.Label(starter, text="Select Number of Players", font=("Arial", 20, "bold"), bg=bg_color).pack(pady=20)
    
    player_colors = ["#e06666", "#6699cc", "#66cc66", "#e6b800"]
    for n in range(1, 5):
        btn = styled_button(starter, f"{n} Player", lambda x=n: setup_players(x),
                            player_colors[n-1], width=24, height=2, font_size=15)
        btn.pack(pady=10)

# ---------------------------
# Main Window
# ---------------------------
bg_color = "#d9f2e6"
root=tk.Tk()
root.title("🎲 Roll and Race")
root.geometry("850x700")
root.configure(bg=bg_color)

title_label=tk.Label(root,text="🎲 Roll and Race 🎲",font=("Verdana",28,"bold"),fg="#1a237e",bg=bg_color)
title_label.pack(pady=25)

main_frame=tk.Frame(root,bg=bg_color)
main_frame.pack(expand=True)

# ---------------------------
# Menu (persistent)
# ---------------------------
menu_bar = tk.Menu(root, font=("Arial",14))
root.config(menu=menu_bar)

game_menu = tk.Menu(menu_bar, tearoff=0, font=("Arial",14))
game_menu.add_command(label="Home", command=back_to_home)
game_menu.add_command(label="Restart Game", command=restart_game)
game_menu.add_command(label="Leaderboard", command=show_leaderboard)
game_menu.add_command(label="History", command=show_history)
game_menu.add_separator()
game_menu.add_command(label="Save & Exit", command=save_and_exit)

menu_bar.add_cascade(label="Menu", menu=game_menu)

# ---------------------------
# Start Home
# ---------------------------
build_home()
root.mainloop()


