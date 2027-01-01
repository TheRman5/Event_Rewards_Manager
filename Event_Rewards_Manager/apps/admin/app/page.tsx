"use client";
import { useEffect, useState } from 'react';
import { authorizedFetch, supabase } from '../lib/supabase';

type Event={id:string;name:string;venue_name:string;start_time:string;status:string};
export default function Dashboard(){
 const [email,setEmail]=useState(''); const [password,setPassword]=useState('');
 const [signed,setSigned]=useState(false);const [events,setEvents]=useState<Event[]>([]);
 const [error,setError]=useState('');const [name,setName]=useState('');
 const [venue,setVenue]=useState('');const [start,setStart]=useState('');const [end,setEnd]=useState('');
 const [polygon,setPolygon]=useState('[[-84,35],[-83.99,35],[-83.99,35.01],[-84,35]]');
 useEffect(()=>{try{supabase().auth.getSession().then(({data})=>setSigned(!!data.session));}catch(e){setError(String(e));}},[]);
 async function load(){try{setEvents(await authorizedFetch('/api/v1/admin/events'));setError('');}catch(e){setError(String(e));}}
 useEffect(()=>{if(signed)void load();},[signed]);
 async function login(e:React.FormEvent){e.preventDefault();try{const {error}=await supabase().auth.signInWithPassword({email,password});if(error)throw error;setSigned(true);setError('');}catch(e){setError(String(e));}}
 async function create(e:React.FormEvent){e.preventDefault();try{
   await authorizedFetch('/api/v1/admin/events',{method:'POST',body:JSON.stringify({name,venue_name:venue,start_time:new Date(start).toISOString(),end_time:new Date(end).toISOString(),polygon:JSON.parse(polygon)})});
   setName('');setError('');await load();
  }catch(e){setError(String(e));}}
 return <main><h1>University event management</h1><p className="muted">Starter dashboard. Events are created as drafts; public publishing and map editing are upcoming milestones.</p>
 {error&&<p className="error" role="alert">{error}</p>}
 {!signed?<section><h2>Administrator login</h2><form onSubmit={login}><label>Email<input type="email" value={email} onChange={e=>setEmail(e.target.value)} required/></label><label>Password<input type="password" value={password} onChange={e=>setPassword(e.target.value)} required/></label><button>Sign in</button></form></section>
 :<><button onClick={async()=>{await supabase().auth.signOut();setSigned(false);setEvents([]);}}>Sign out</button>
 <section><h2>Create event draft</h2><form onSubmit={create}>
 <label>Event name<input required minLength={3} value={name} onChange={e=>setName(e.target.value)}/></label>
 <label>Venue name<input required value={venue} onChange={e=>setVenue(e.target.value)}/></label>
 <label>Start (local time)<input required type="datetime-local" value={start} onChange={e=>setStart(e.target.value)}/></label>
 <label>End (local time)<input required type="datetime-local" value={end} onChange={e=>setEnd(e.target.value)}/></label>
 <label>Polygon coordinates (GeoJSON ring: longitude,latitude)<textarea required rows={3} value={polygon} onChange={e=>setPolygon(e.target.value)}/></label>
 <p className="muted">Polygon editor is not implemented yet. Enter a closed coordinate ring; the server validates the geometry.</p>
 <button>Create draft</button></form></section>
 <section><h2>Events</h2><button onClick={load}>Refresh</button><table><thead><tr><th>Event</th><th>Venue</th><th>Start</th><th>Status</th></tr></thead><tbody>{events.map(e=><tr key={e.id}><td>{e.name}</td><td>{e.venue_name}</td><td>{new Date(e.start_time).toLocaleString()}</td><td>{e.status}</td></tr>)}</tbody></table></section></>}
 </main>;
}
