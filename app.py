from flask import Flask, request, jsonify, render_template, session, redirect, url_for
import time, random, threading

app = Flask(__name__)
app.secret_key = "deliverx_secret_2024"
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True

# ─────────────────────────────────────────────
#  USER DATABASE
# ─────────────────────────────────────────────
users = {
    "mehek": {"password": "1234", "name": "Mehek Parmar", "order_history": []},
    "demo":  {"password": "demo", "name": "Demo User",    "order_history": []},
}

# ─────────────────────────────────────────────
#  RESTAURANT DATA
# ─────────────────────────────────────────────
restaurants = {
    "North Indian": [
        {"id":"r1","name":"Biryani Blues",    "rating":4.5,"time":"30 min","emoji":"🍛","price_range":"₹200-500"},
        {"id":"r2","name":"Punjabi Tadka",    "rating":4.2,"time":"25 min","emoji":"🫕","price_range":"₹150-400"},
        {"id":"r3","name":"Dal Makhani House","rating":4.7,"time":"35 min","emoji":"🥘","price_range":"₹250-600"},
    ],
    "South Indian": [
        {"id":"r4","name":"Dosa Delight",   "rating":4.6,"time":"20 min","emoji":"🫓","price_range":"₹100-300"},
        {"id":"r5","name":"Idli Corner",    "rating":4.3,"time":"15 min","emoji":"🍽️","price_range":"₹80-250"},
        {"id":"r6","name":"Chettinad Spice","rating":4.8,"time":"40 min","emoji":"🌶️","price_range":"₹300-700"},
    ],
    "Chinese": [
        {"id":"r7","name":"Dragon Wok",    "rating":4.4,"time":"25 min","emoji":"🥡","price_range":"₹200-500"},
        {"id":"r8","name":"Noodle House",  "rating":4.1,"time":"30 min","emoji":"🍜","price_range":"₹150-400"},
        {"id":"r9","name":"Dim Sum Palace","rating":4.6,"time":"35 min","emoji":"🥟","price_range":"₹250-600"},
    ],
    "Italian": [
        {"id":"r10","name":"Pizza Hub",     "rating":4.5,"time":"30 min","emoji":"🍕","price_range":"₹300-700"},
        {"id":"r11","name":"Pasta Palace",  "rating":4.3,"time":"25 min","emoji":"🍝","price_range":"₹250-600"},
        {"id":"r12","name":"Bella Italia",  "rating":4.7,"time":"40 min","emoji":"🫙","price_range":"₹350-800"},
    ],
    "Fast Food": [
        {"id":"r13","name":"Burger Barn",  "rating":4.2,"time":"20 min","emoji":"🍔","price_range":"₹150-400"},
        {"id":"r14","name":"Fries & More", "rating":4.0,"time":"15 min","emoji":"🍟","price_range":"₹100-300"},
        {"id":"r15","name":"Wrap Station", "rating":4.4,"time":"20 min","emoji":"🌯","price_range":"₹120-350"},
    ],
    "Desserts": [
        {"id":"r16","name":"Sweet Tooth",    "rating":4.8,"time":"15 min","emoji":"🍰","price_range":"₹100-400"},
        {"id":"r17","name":"Ice Cream Land", "rating":4.6,"time":"10 min","emoji":"🍦","price_range":"₹80-300"},
        {"id":"r18","name":"Mithai Magic",   "rating":4.5,"time":"20 min","emoji":"🪔","price_range":"₹150-500"},
    ],
}

menus = {
    "r1": [{"name":"Chicken Biryani","price":280},{"name":"Veg Biryani","price":220},{"name":"Mutton Biryani","price":350},{"name":"Raita","price":60}],
    "r2": [{"name":"Butter Chicken","price":320},{"name":"Paneer Tikka","price":280},{"name":"Dal Tadka","price":180},{"name":"Naan","price":40}],
    "r3": [{"name":"Dal Makhani","price":220},{"name":"Rajma Chawal","price":180},{"name":"Kadai Paneer","price":260},{"name":"Roti","price":30}],
    "r4": [{"name":"Masala Dosa","price":120},{"name":"Plain Dosa","price":90},{"name":"Rava Dosa","price":110},{"name":"Sambar","price":40}],
    "r5": [{"name":"Idli (4 pcs)","price":80},{"name":"Medu Vada","price":70},{"name":"Upma","price":90},{"name":"Filter Coffee","price":50}],
    "r6": [{"name":"Chettinad Chicken","price":380},{"name":"Pepper Mutton","price":420},{"name":"Kothu Parotta","price":160},{"name":"Payasam","price":80}],
    "r7": [{"name":"Hakka Noodles","price":180},{"name":"Fried Rice","price":160},{"name":"Manchurian","price":200},{"name":"Spring Roll","price":120}],
    "r8": [{"name":"Schezwan Noodles","price":200},{"name":"Chowmein","price":180},{"name":"Wonton Soup","price":150},{"name":"Fried Wontons","price":160}],
    "r9": [{"name":"Steamed Dimsums","price":220},{"name":"Fried Dimsums","price":240},{"name":"Hot & Sour Soup","price":160},{"name":"Peking Duck","price":480}],
    "r10":[{"name":"Margherita Pizza","price":320},{"name":"Pepperoni Pizza","price":420},{"name":"BBQ Chicken","price":450},{"name":"Garlic Bread","price":120}],
    "r11":[{"name":"Spaghetti Carbonara","price":380},{"name":"Penne Arrabbiata","price":320},{"name":"Fettuccine Alfredo","price":360},{"name":"Tiramisu","price":180}],
    "r12":[{"name":"Lasagna","price":420},{"name":"Risotto","price":380},{"name":"Bruschetta","price":160},{"name":"Panna Cotta","price":200}],
    "r13":[{"name":"Classic Burger","price":180},{"name":"Double Patty","price":260},{"name":"Veggie Burger","price":160},{"name":"Fries","price":80}],
    "r14":[{"name":"Large Fries","price":100},{"name":"Loaded Fries","price":160},{"name":"Onion Rings","price":120},{"name":"Dip Combo","price":80}],
    "r15":[{"name":"Chicken Wrap","price":180},{"name":"Paneer Wrap","price":160},{"name":"Egg Wrap","price":150},{"name":"Smoothie","price":120}],
    "r16":[{"name":"Chocolate Cake","price":220},{"name":"Red Velvet","price":260},{"name":"Cheesecake","price":280},{"name":"Brownie","price":120}],
    "r17":[{"name":"Vanilla Scoop","price":80},{"name":"Chocolate Sundae","price":140},{"name":"Fruit Sorbet","price":120},{"name":"Waffle Cone","price":160}],
    "r18":[{"name":"Gulab Jamun","price":80},{"name":"Rasgulla","price":90},{"name":"Kheer","price":100},{"name":"Jalebi","price":70}],
}

# ─────────────────────────────────────────────
#  WORKERS
# ─────────────────────────────────────────────
workers = {
    1: {"name":"Ravi Kumar",  "zone":"Bandra West", "tasks":[],"last_heartbeat":0,"alive":False,"total_delivered":0,"avatar":"🛵","speed":8},
    2: {"name":"Priya Sharma","zone":"Andheri East","tasks":[],"last_heartbeat":0,"alive":False,"total_delivered":0,"avatar":"🚴","speed":6},
    3: {"name":"Arjun Singh", "zone":"Dadar",       "tasks":[],"last_heartbeat":0,"alive":False,"total_delivered":0,"avatar":"🏍️","speed":9},
}

tasks  = []
events = []
TIMEOUT = 999

# ─────────────────────────────────────────────
#  ML FUNCTIONS
# ─────────────────────────────────────────────
def ml_recommend_restaurants(username, cuisine):
    base    = restaurants.get(cuisine, [])
    history = users.get(username, {}).get("order_history", [])
    visited = {o.get("restaurant_id") for o in history}
    def score(r):
        boost = 0.3 if r["id"] in visited else 0
        return r["rating"] + boost + random.uniform(0, 0.05)
    return sorted(base, key=lambda r: -score(r))

def ml_estimate_delivery(worker_id, item_count):
    w = workers.get(worker_id)
    if not w: return "N/A"
    base         = 15
    load_penalty = len(w["tasks"]) * 5
    speed_bonus  = max(0, 10 - w["speed"])
    item_penalty = item_count * 2
    total        = base + load_penalty + speed_bonus + item_penalty
    return f"{int(total)}-{int(total)+5} min"

def ml_best_worker(priority):
    active = [wid for wid, w in workers.items() if w["alive"]]
    if not active: return None
    def worker_score(wid):
        w    = workers[wid]
        load = len(w["tasks"])
        spd  = w["speed"]
        if priority == "HIGH":   return spd - (load * 2)
        elif priority == "LOW":  return -load
        else:                    return spd - load
    return max(active, key=worker_score)

def ml_cuisine_popularity():
    counts = {c: 0 for c in restaurants}
    for u in users.values():
        for o in u.get("order_history", []):
            c = o.get("cuisine")
            if c in counts:
                counts[c] += 1
    for c in counts:
        counts[c] += random.randint(1, 10)
    total = sum(counts.values())
    return {c: round(v/total*100, 1) for c, v in counts.items()}

# ─────────────────────────────────────────────
#  SCHEDULER HELPERS
# ─────────────────────────────────────────────
def assign_task(task):
    wid = ml_best_worker(task.get("priority","MEDIUM"))
    if not wid:
        log_event("⚠️ No active workers! Order queued.", "warning")
        return None
    workers[wid]["tasks"].append(task["id"])
    task["worker_id"]   = wid
    task["worker_name"] = workers[wid]["name"]
    task["status"]      = "Assigned"
    task["eta"]         = ml_estimate_delivery(wid, len(task.get("items",[])))
    log_event(f"📦 Order #{task['id']} from {task['restaurant']} → {workers[wid]['name']} (ML Smart Assignment · ETA {task['eta']})", "success")
    return wid

def log_event(msg, level="info"):
    events.insert(0, {"message": msg, "level": level, "time": time.strftime("%H:%M:%S")})
    if len(events) > 40: events.pop()

def reassign_tasks(worker_id):
    wname = workers[worker_id]["name"]
    stuck = workers[worker_id]["tasks"][:]
    workers[worker_id]["tasks"] = []
    for tid in stuck:
        t = next((x for x in tasks if x["id"] == tid), None)
        if t:
            t["worker_id"] = t["worker_name"] = None
            t["status"] = "Reassigning..."
            new = assign_task(t)
            if new:
                log_event(f"🔄 Fault tolerance: Order #{tid} reassigned from {wname} → {workers[new]['name']}", "warning")

# ─────────────────────────────────────────────
#  DISTRIBUTED BACKGROUND SCHEDULER THREAD
#  Continuously monitors pending orders and
#  assigns them as soon as workers come online
# ─────────────────────────────────────────────
def background_scheduler():
    """
    Distributed computing concept: autonomous scheduler daemon
    Runs independently, polls for unassigned tasks every 2 seconds
    and assigns them using ML-based worker selection
    """
    while True:
        try:
            # Find all pending/unassigned tasks
            pending = [t for t in tasks if t.get("status") in ("Pending", "Reassigning...") and not t.get("worker_id")]
            if pending:
                active = [wid for wid, w in workers.items() if w["alive"]]
                if active:
                    for t in pending:
                        wid = assign_task(t)
                        if wid:
                            log_event(f"⚡ Auto-scheduler: Order #{t['id']} from {t['restaurant']} → {workers[wid]['name']}", "success")
        except Exception as e:
            pass
        time.sleep(2)  # poll every 2 seconds

# ─────────────────────────────────────────────
#  AUTH ROUTES
# ─────────────────────────────────────────────
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        data = request.json or {}
        u    = data.get('username','').strip().lower()
        p    = data.get('password','')
        if u in users and users[u]['password'] == p:
            session['username'] = u
            session['name']     = users[u]['name']
            return jsonify({"ok": True, "name": users[u]['name']})
        return jsonify({"ok": False, "error": "Invalid username or password"})
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/user')
def user_home():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('user.html', name=session['name'])

@app.route('/admin')
def admin():
    return render_template('index.html')

# ─────────────────────────────────────────────
#  USER API
# ─────────────────────────────────────────────
@app.route('/api/cuisines')
def get_cuisines():
    popularity     = ml_cuisine_popularity()
    cuisine_emojis = {"North Indian":"🍛","South Indian":"🫓","Chinese":"🥡","Italian":"🍕","Fast Food":"🍔","Desserts":"🍰"}
    result = []
    for c in restaurants:
        result.append({"name":c,"emoji":cuisine_emojis.get(c,"🍽️"),"count":len(restaurants[c]),"popularity":popularity.get(c,0)})
    result.sort(key=lambda x: -x["popularity"])
    return jsonify(result)

@app.route('/api/restaurants/<cuisine>')
def get_restaurants(cuisine):
    username = session.get('username','')
    recs     = ml_recommend_restaurants(username, cuisine)
    return jsonify({"restaurants": recs, "cuisine": cuisine})

@app.route('/api/menu/<restaurant_id>')
def get_menu(restaurant_id):
    menu = menus.get(restaurant_id, [])
    info = None
    for cl in restaurants.values():
        for r in cl:
            if r["id"] == restaurant_id:
                info = r; break
    return jsonify({"menu": menu, "restaurant": info})

@app.route('/api/place_order', methods=['POST'])
def place_user_order():
    if 'username' not in session:
        return jsonify({"ok": False, "error": "Not logged in"})
    data       = request.json or {}
    username   = session['username']
    items      = data.get('items', [])
    total      = data.get('total', 0)
    restaurant = data.get('restaurant', '')
    rest_id    = data.get('restaurant_id', '')
    cuisine    = data.get('cuisine', '')
    priority   = "HIGH" if total > 500 else ("MEDIUM" if total > 200 else "LOW")

    task = {
        "id":            len(tasks)+1,
        "restaurant":    restaurant,
        "restaurant_id": rest_id,
        "cuisine":       cuisine,
        "items":         items,
        "total":         total,
        "priority":      priority,
        "user":          session['name'],
        "username":      username,
        "worker_id":     None,
        "worker_name":   None,
        "status":        "Pending",
        "eta":           "Calculating...",
        "created_at":    time.strftime("%H:%M:%S")
    }
    wid = assign_task(task)
    tasks.append(task)
    users[username]["order_history"].append({
        "restaurant_id": rest_id,
        "restaurant":    restaurant,
        "cuisine":       cuisine,
        "total":         total,
        "time":          time.strftime("%H:%M:%S")
    })
    return jsonify({"ok": True, "task": task, "assigned_to": wid, "eta": task.get("eta","N/A")})

@app.route('/api/my_orders')
def my_orders():
    if 'username' not in session: return jsonify([])
    username = session['username']
    return jsonify([t for t in tasks if t.get('username') == username][-10:])

# ─────────────────────────────────────────────
#  ADMIN / SCHEDULER ROUTES
# ─────────────────────────────────────────────
@app.route('/heartbeat/<int:worker_id>', methods=['POST'])
def heartbeat(worker_id):
    if worker_id in workers:
        was_dead = not workers[worker_id]["alive"]
        workers[worker_id]["last_heartbeat"] = time.time()
        workers[worker_id]["alive"] = True
        if was_dead:
            log_event(f"💚 {workers[worker_id]['name']} came back online!", "success")
    return jsonify({"status":"ok"})

@app.route('/check')
def check_workers():
    for wid, w in workers.items():
        if w["alive"] and w["last_heartbeat"] != 0 and (time.time()-w["last_heartbeat"] > TIMEOUT):
            w["alive"] = False
            log_event(f"💀 {w['name']} FAILED — heartbeat timeout!", "error")
            reassign_tasks(wid)
    return jsonify(workers)

@app.route('/complete/<int:task_id>', methods=['POST'])
def complete_task(task_id):
    t = next((x for x in tasks if x["id"] == task_id), None)
    if t and t["worker_id"]:
        wid = t["worker_id"]
        workers[wid]["tasks"]           = [x for x in workers[wid]["tasks"] if x != task_id]
        workers[wid]["total_delivered"] += 1
        t["status"]    = "Delivered ✅"
        t["worker_id"] = None
        log_event(f"✅ Order #{task_id} from {t['restaurant']} delivered by {t['worker_name']}!", "success")
    return jsonify({"ok": True})

@app.route('/simulate_failure/<int:worker_id>', methods=['POST'])
def simulate_failure(worker_id):
    if worker_id in workers:
        workers[worker_id]["alive"]          = False
        workers[worker_id]["last_heartbeat"] = 0
        log_event(f"🔴 SIMULATED FAILURE: {workers[worker_id]['name']} went offline!", "error")
        reassign_tasks(worker_id)
    return jsonify({"ok": True})

@app.route('/revive/<int:worker_id>', methods=['POST'])
def revive_worker(worker_id):
    if worker_id in workers:
        workers[worker_id]["alive"]          = True
        workers[worker_id]["last_heartbeat"] = time.time()
        log_event(f"💚 {workers[worker_id]['name']} is back online!", "success")
        # ── Distributed: immediately drain pending queue when worker joins ──
        pending = [t for t in tasks if t.get("status") in ("Pending","Reassigning...") and not t.get("worker_id")]
        for t in pending:
            wid = assign_task(t)
            if wid:
                log_event(f"⚡ Pending order #{t['id']} auto-assigned to {workers[wid]['name']}!", "success")
    return jsonify({"ok": True})

@app.route('/status')
def status():
    check_workers()
    return jsonify({
        "workers": workers,
        "tasks":   tasks[-20:],
        "events":  events[:15],
        "stats": {
            "total_orders":   len(tasks),
            "active_workers": sum(1 for w in workers.values() if w["alive"]),
            "total_workers":  len(workers),
            "pending":        sum(1 for t in tasks if t["status"]=="Assigned")
        }
    })

@app.route('/order', methods=['POST'])
def create_order():
    data = request.json or {}
    task = {
        "id":          len(tasks)+1,
        "restaurant":  data.get("restaurant","Test Restaurant"),
        "priority":    data.get("priority","MEDIUM"),
        "items":       [],
        "total":       0,
        "user":        "Admin",
        "worker_id":   None,
        "worker_name": None,
        "status":      "Pending",
        "eta":         "N/A",
        "created_at":  time.strftime("%H:%M:%S")
    }
    wid = assign_task(task)
    tasks.append(task)
    return jsonify({"task": task, "assigned_to": wid})

if __name__ == '__main__':
    log_event("🚀 DeliverX started — all workers OFFLINE", "warning")
    log_event("💡 Click Revive All to bring workers online", "info")
    log_event("🤖 ML: Smart assignment + ETA prediction + Recommendations active", "info")
    log_event("⚡ Distributed background scheduler thread started", "info")
    # ── Start autonomous distributed scheduler daemon ──
    scheduler_thread = threading.Thread(target=background_scheduler, daemon=True)
    scheduler_thread.start()
    app.run(debug=True, port=8080, use_reloader=False)
