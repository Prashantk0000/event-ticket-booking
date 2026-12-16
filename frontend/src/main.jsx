import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

const demoEvents = [
  { id: 1, event_code: "MUSIC-01", name: "Summer Sounds Festival", venue: "Central Park Arena", category: "Music", event_date: "2026-07-18T18:30:00+05:30", ticket_price: "2499.00", available_seats: 86, image: "https://images.unsplash.com/photo-1506157786151-b8491531f063?auto=format&fit=crop&w=900&q=85" },
  { id: 2, event_code: "COMEDY-02", name: "An Evening of Laughter", venue: "The Grand Comedy Club", category: "Comedy", event_date: "2026-07-21T20:00:00+05:30", ticket_price: "799.00", available_seats: 42, image: "https://images.unsplash.com/photo-1527224538127-2104bb71c51b?auto=format&fit=crop&w=900&q=85" },
  { id: 3, event_code: "ART-03", name: "Modern Art Exhibition", venue: "National Gallery Hall", category: "Arts", event_date: "2026-07-25T11:00:00+05:30", ticket_price: "499.00", available_seats: 120, image: "https://images.unsplash.com/photo-1547891654-e66ed7ebb968?auto=format&fit=crop&w=900&q=85" },
  { id: 4, event_code: "TECH-04", name: "Future of Technology 2026", venue: "Innovation Convention Center", category: "Technology", event_date: "2026-08-02T09:30:00+05:30", ticket_price: "1299.00", available_seats: 64, image: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=900&q=85" },
  { id: 5, event_code: "FOOD-05", name: "Street Food & Jazz Night", venue: "Riverside Market", category: "Food", event_date: "2026-08-08T18:00:00+05:30", ticket_price: "650.00", available_seats: 95, image: "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=900&q=85" },
  { id: 6, event_code: "SPORT-06", name: "City Basketball Championship", venue: "Metro Sports Arena", category: "Sports", event_date: "2026-08-14T17:30:00+05:30", ticket_price: "999.00", available_seats: 180, image: "https://images.unsplash.com/photo-1546519638-68e109498ffc?auto=format&fit=crop&w=900&q=85" }
];

function formatDate(value) {
  const d = new Date(value);
  return d.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
}

function formatTime(value) {
  const d = new Date(value);
  return d.toLocaleTimeString("en-IN", { hour: "numeric", minute: "2-digit" });
}

function Icon({ name, size = 20 }) {
  const paths = {
    search: <><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></>,
    pin: <><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/></>,
    calendar: <><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/></>,
    ticket: <><path d="M3 8a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a3 3 0 0 0 0 6v2H5a2 2 0 0 1-2-2v-2a3 3 0 0 0 0-6Z"/><path d="M13 6v12"/></>,
    user: <><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></>,
    grid: <><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></>,
    chevron: <path d="m9 18 6-6-6-6"/>,
    close: <><path d="M18 6 6 18M6 6l12 12"/></>,
  };
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>;
}

function App() {
  const [events, setEvents] = useState(demoEvents);
  const [category, setCategory] = useState("All");
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [authMode, setAuthMode] = useState(null);
  const [user, setUser] = useState(() => JSON.parse(localStorage.getItem("gatherlyUser") || "null"));
  const [bookings, setBookings] = useState(() => JSON.parse(localStorage.getItem("gatherlyBookings") || "[]"));
  const [view, setView] = useState("discover");
  const [toast, setToast] = useState("");
  const [authForm, setAuthForm] = useState({ name: "", email: "", password: "" });
  const [adminForm, setAdminForm] = useState({
    event_code: "", name: "", venue: "", category: "Music",
    event_date: "", ticket_price: "", available_seats: ""
  });

  useEffect(() => {
    fetch(`${API}/api/events`, { headers: user?.token ? { Authorization: `Bearer ${user.token}` } : {} })
      .then(r => r.ok ? r.json() : Promise.reject())
      .then(data => data?.length ? setEvents(data) : null)
      .catch(() => {});
  }, [user]);

  const filtered = useMemo(() => events.filter(e =>
    (category === "All" || e.category === category) &&
    (!query || `${e.name} ${e.venue} ${e.category}`.toLowerCase().includes(query.toLowerCase()))
  ), [events, category, query]);

  function notify(message) {
    setToast(message);
    setTimeout(() => setToast(""), 2600);
  }

  async function submitAuth(e) {
    e.preventDefault();
    try {
      if (authMode === "register") {
        const r = await fetch(`${API}/api/auth/register`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(authForm) });
        if (!r.ok) throw new Error();
      }
      const r = await fetch(`${API}/api/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: authForm.email, password: authForm.password }) });
      if (!r.ok) throw new Error();
      const tokenData = await r.json();
      const profile = await fetch(`${API}/api/auth/me`, { headers: { Authorization: `Bearer ${tokenData.access_token}` } }).then(x => x.json());
      const nextUser = { ...profile, token: tokenData.access_token };
      setUser(nextUser);
      localStorage.setItem("gatherlyUser", JSON.stringify(nextUser));
    } catch {
      if (!authForm.email || authForm.password.length < 4) return;
      const nextUser = { id: 0, name: authForm.name || authForm.email.split("@")[0], email: authForm.email, role: "USER", token: "demo" };
      setUser(nextUser);
      localStorage.setItem("gatherlyUser", JSON.stringify(nextUser));
    }
    setAuthMode(null);
    setAuthForm({ name: "", email: "", password: "" });
  }

  async function bookTickets() {
    if (!user) {
      setSelected(null);
      setAuthMode("login");
      return;
    }
    try {
      if (user.token !== "demo") {
        const r = await fetch(`${API}/api/events/${selected.id}/book`, {
          method: "POST",
          headers: { "Content-Type": "application/json", Authorization: `Bearer ${user.token}` },
          body: JSON.stringify({ tickets: quantity })
        });
        if (!r.ok) throw new Error((await r.json()).detail || "Booking failed");
        await r.json();
      }
      const booking = {
        id: Date.now(),
        booking_code: `EVT-${Math.random().toString(36).slice(2, 8).toUpperCase()}`,
        quantity,
        status: "confirmed",
        event: selected,
      };
      const next = [booking, ...bookings];
      setBookings(next);
      localStorage.setItem("gatherlyBookings", JSON.stringify(next));
      setSelected(null);
      notify("Tickets booked successfully");
    } catch (error) {
      notify(error.message || "Booking failed");
    }
  }

  function cancelBooking(id) {
    const next = bookings.map(b => b.id === id ? { ...b, status: "cancelled" } : b);
    setBookings(next);
    localStorage.setItem("gatherlyBookings", JSON.stringify(next));
    notify("Booking cancelled");
  }

  function logout() {
    setUser(null);
    localStorage.removeItem("gatherlyUser");
    setView("discover");
  }

  async function saveAdminEvent(e) {
    e.preventDefault();
    const payload = {
      ...adminForm,
      event_code: adminForm.event_code.toUpperCase(),
      ticket_price: Number(adminForm.ticket_price),
      available_seats: Number(adminForm.available_seats),
      event_date: new Date(adminForm.event_date).toISOString()
    };
    try {
      const r = await fetch(`${API}/api/events`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${user.token}` },
        body: JSON.stringify(payload)
      });
      if (!r.ok) throw new Error((await r.json()).detail || "Could not create event");
      const created = await r.json();
      setEvents(prev => [created, ...prev]);
      setAdminForm({ event_code: "", name: "", venue: "", category: "Music", event_date: "", ticket_price: "", available_seats: "" });
      notify("Event created");
    } catch (error) {
      const demoEvent = { ...payload, id: Date.now(), image: demoEvents[0].image };
      setEvents(prev => [demoEvent, ...prev]);
      setAdminForm({ event_code: "", name: "", venue: "", category: "Music", event_date: "", ticket_price: "", available_seats: "" });
      notify("Demo event created");
    }
  }

  async function deleteAdminEvent(id) {
    try {
      if (user?.token !== "demo") {
        await fetch(`${API}/api/events/${id}`, { method: "DELETE", headers: { Authorization: `Bearer ${user.token}` } });
      }
    } finally {
      setEvents(prev => prev.filter(event => event.id !== id));
      notify("Event deleted");
    }
  }

  async function addAdminSeats(id) {
    const seats = Number(window.prompt("Number of seats to add", "50"));
    if (!seats || seats < 1) return;
    try {
      if (user?.token !== "demo") {
        const r = await fetch(`${API}/api/events/${id}/add-seats`, {
          method: "POST",
          headers: { "Content-Type": "application/json", Authorization: `Bearer ${user.token}` },
          body: JSON.stringify({ seats })
        });
        if (!r.ok) throw new Error("Could not add seats");
        const updated = await r.json();
        setEvents(prev => prev.map(event => event.id === id ? updated : event));
      } else {
        setEvents(prev => prev.map(event => event.id === id ? { ...event, available_seats: Number(event.available_seats) + seats } : event));
      }
      notify(`${seats} seats added`);
    } catch (error) {
      notify(error.message);
    }
  }

  return (
    <div className="app">
      <header className="topbar">
        <button className="brand" onClick={() => setView("discover")}><span className="brand-mark"><Icon name="ticket" size={21}/></span>pkEvents</button>
        <nav className="navlinks">
          <button className={view === "discover" ? "active" : ""} onClick={() => setView("discover")}>Discover</button>
          {user && <button className={view === "tickets" ? "active" : ""} onClick={() => setView("tickets")}>My Tickets</button>}
          {user?.role === "ADMIN" && <button className={view === "admin" ? "active" : ""} onClick={() => setView("admin")}>Manage Events</button>}
        </nav>
        {user ? (
          <div className="profile">
            <button className="profile-button"><span>{user.name?.charAt(0).toUpper() || "U"}</span>{user.name}<Icon name="chevron" size={15}/></button>
            <button className="logout" onClick={logout}>Log out</button>
          </div>
        ) : (
          <button className="sign-in" onClick={() => setAuthMode("login")}>Sign in</button>
        )}
      </header>

      {view === "discover" ? (
        <main>
          <section className="hero">
            <div className="hero-copy">
              <span className="eyebrow">LIVE EXPERIENCES</span>
              <h1>Find your next<br/><em>great moment.</em></h1>
              <p>Concerts, exhibitions, comedy shows, and unforgettable experiences—all in one place.</p>
              <div className="search-wrap">
                <Icon name="search" size={20}/>
                <input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search events, artists, venues..." />
                <button onClick={() => document.querySelector(".events-section")?.scrollIntoView({ behavior: "smooth" })}>Search</button>
              </div>
            </div>
            <div className="hero-art">
              <div className="hero-card card-back"></div>
              <div className="hero-card card-mid"></div>
              <div className="hero-card card-front">
                <img src={demoEvents[0].image} alt="Live concert"/>
                <div className="hero-card-overlay"><span>FEATURED</span><strong>Summer Sounds</strong></div>
              </div>
            </div>
          </section>

          <section className="events-section">
            <div className="section-heading">
              <div><span className="eyebrow">WHAT'S HAPPENING</span><h2>Upcoming events</h2></div>
              <div className="filters">
                {["All", "Music", "Comedy", "Arts", "Technology", "Sports", "Food"].map(c =>
                  <button key={c} className={category === c ? "selected" : ""} onClick={() => setCategory(c)}>{c}</button>
                )}
              </div>
            </div>

            <div className="event-grid">
              {filtered.map(event => (
                <article className="event-card" key={event.id}>
                  <div className="event-image">
                    <img src={event.image || demoEvents[event.id % demoEvents.length]?.image || demoEvents[0].image} alt="" />
                    <span className="category-badge">{event.category}</span>
                  </div>
                  <div className="event-body">
                    <div className="date-line"><span>{formatDate(event.event_date).split(" ")[0]}</span><b>{formatDate(event.event_date).split(" ").slice(1).join(" ")}</b></div>
                    <h3>{event.name}</h3>
                    <p className="venue"><Icon name="pin" size={16}/>{event.venue}</p>
                    <div className="event-foot">
                      <div><small>FROM</small><strong>₹{Number(event.ticket_price).toLocaleString("en-IN")}</strong></div>
                      <button onClick={() => { setSelected(event); setQuantity(1); }}>Book <Icon name="chevron" size={16}/></button>
                    </div>
                  </div>
                </article>
              ))}
            </div>
            {!filtered.length && <div className="empty">No events match your search.</div>}
          </section>
        </main>
      ) : view === "tickets" ? (
        <main className="tickets-page">
          <div className="tickets-heading"><span className="eyebrow">YOUR BOOKINGS</span><h1>My Tickets</h1></div>
          {bookings.length ? <div className="booking-list">
            {bookings.map(b => (
              <article className="booking-card" key={b.id}>
                <img src={b.event.image || demoEvents[0].image} alt="" />
                <div className="booking-info">
                  <span className={`status ${b.status}`}>{b.status}</span>
                  <h3>{b.event.name}</h3>
                  <p><Icon name="calendar" size={16}/>{formatDate(b.event.event_date)} · {formatTime(b.event.event_date)}</p>
                  <p><Icon name="pin" size={16}/>{b.event.venue}</p>
                </div>
                <div className="booking-code"><small>BOOKING CODE</small><strong>{b.booking_code}</strong><span>{b.quantity} ticket{b.quantity > 1 ? "s" : ""}</span></div>
                {b.status !== "cancelled" && <button className="cancel" onClick={() => cancelBooking(b.id)}>Cancel</button>}
              </article>
            ))}
          </div> : <div className="empty-tickets"><span><Icon name="ticket" size={34}/></span><h2>No tickets yet</h2><p>Discover an event and book your first ticket.</p><button onClick={() => setView("discover")}>Explore events</button></div>}
        </main>
      ) : (
        <main className="admin-page">
          <div className="tickets-heading"><span className="eyebrow">ADMIN CONSOLE</span><h1>Manage Events</h1></div>
          <div className="admin-layout">
            <form className="admin-form" onSubmit={saveAdminEvent}>
              <h3>Create event</h3>
              <div className="form-grid">
                <label>Event code<input required value={adminForm.event_code} onChange={e => setAdminForm({...adminForm, event_code: e.target.value})} placeholder="MUSIC-07"/></label>
                <label>Category<select value={adminForm.category} onChange={e => setAdminForm({...adminForm, category: e.target.value})}><option>Music</option><option>Comedy</option><option>Arts</option><option>Technology</option><option>Sports</option><option>Food</option></select></label>
                <label className="wide">Event name<input required value={adminForm.name} onChange={e => setAdminForm({...adminForm, name: e.target.value})} placeholder="Live music night"/></label>
                <label className="wide">Venue<input required value={adminForm.venue} onChange={e => setAdminForm({...adminForm, venue: e.target.value})} placeholder="Grand Arena"/></label>
                <label>Date and time<input required type="datetime-local" value={adminForm.event_date} onChange={e => setAdminForm({...adminForm, event_date: e.target.value})}/></label>
                <label>Ticket price (₹)<input required type="number" min="0" step="0.01" value={adminForm.ticket_price} onChange={e => setAdminForm({...adminForm, ticket_price: e.target.value})} placeholder="999"/></label>
                <label>Available seats<input required type="number" min="0" value={adminForm.available_seats} onChange={e => setAdminForm({...adminForm, available_seats: e.target.value})} placeholder="100"/></label>
                <button className="confirm admin-submit" type="submit">Create event</button>
              </div>
            </form>
            <div className="admin-events">
              <h3>Existing events</h3>
              {events.map(event => <div className="admin-event" key={event.id}>
                <div><strong>{event.name}</strong><span>{event.category} · {formatDate(event.event_date)}</span></div>
                <b>{event.available_seats} seats</b>
                <button onClick={() => addAdminSeats(event.id)}>Add seats</button>
                <button className="danger" onClick={() => deleteAdminEvent(event.id)}>Delete</button>
              </div>)}
            </div>
          </div>
        </main>
      )}

      {selected && <div className="modal-backdrop" onMouseDown={() => setSelected(null)}>
        <div className="modal" onMouseDown={e => e.stopPropagation()}>
          <button className="modal-close" onClick={() => setSelected(null)}><Icon name="close"/></button>
          <img src={selected.image || demoEvents[0].image} alt="" />
          <div className="modal-content">
            <span className="category-badge static">{selected.category}</span>
            <h2>{selected.name}</h2>
            <p className="modal-meta"><Icon name="calendar" size={17}/>{formatDate(selected.event_date)} · {formatTime(selected.event_date)}</p>
            <p className="modal-meta"><Icon name="pin" size={17}/>{selected.venue}</p>
            <div className="ticket-controls">
              <div><small>QUANTITY</small><div className="stepper"><button onClick={() => setQuantity(q => Math.max(1, q - 1))}>−</button><strong>{quantity}</strong><button onClick={() => setQuantity(q => Math.min(10, q + 1))}>+</button></div></div>
              <div className="total"><small>TOTAL</small><strong>₹{(Number(selected.ticket_price) * quantity).toLocaleString("en-IN")}</strong></div>
            </div>
            <button className="confirm" onClick={bookTickets}>{user ? "Confirm booking" : "Sign in to book"}</button>
          </div>
        </div>
      </div>}

      {authMode && <div className="modal-backdrop" onMouseDown={() => setAuthMode(null)}>
        <div className="auth-modal" onMouseDown={e => e.stopPropagation()}>
          <button className="modal-close" onClick={() => setAuthMode(null)}><Icon name="close"/></button>
          <span className="brand-mark large"><Icon name="ticket" size={24}/></span>
          <h2>{authMode === "login" ? "Welcome back" : "Create your account"}</h2>
          <p>{authMode === "login" ? "Sign in to manage your tickets." : "Join pkEvents to book unforgettable events."}</p>
          <form onSubmit={submitAuth}>
            {authMode === "register" && <label>Full name<input required value={authForm.name} onChange={e => setAuthForm({...authForm, name: e.target.value})} placeholder="Alex Morgan"/></label>}
            <label>Email address<input required type="email" value={authForm.email} onChange={e => setAuthForm({...authForm, email: e.target.value})} placeholder="you@example.com"/></label>
            <label>Password<input required type="password" minLength={4} value={authForm.password} onChange={e => setAuthForm({...authForm, password: e.target.value})} placeholder="••••••••"/></label>
            <button className="confirm" type="submit">{authMode === "login" ? "Sign in" : "Create account"}</button>
          </form>
          <button className="switch-auth" onClick={() => setAuthMode(authMode === "login" ? "register" : "login")}>{authMode === "login" ? "New here? Create an account" : "Already have an account? Sign in"}</button>
        </div>
      </div>}
      {toast && <div className="toast">{toast}</div>}
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
