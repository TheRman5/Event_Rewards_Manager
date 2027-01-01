import { createClient, SupabaseClient } from '@supabase/supabase-js';
let client: SupabaseClient | null = null;
export function supabase() {
  if (!client) {
    const url=process.env.NEXT_PUBLIC_SUPABASE_URL;
    const key=process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
    if(!url || !key) throw new Error('Configure Supabase environment variables');
    client=createClient(url,key);
  }
  return client;
}
export async function authorizedFetch(path:string, options:RequestInit={}){
  const {data:{session}}=await supabase().auth.getSession();
  if(!session) throw new Error('Sign in first');
  const base=process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  const res=await fetch(`${base}${path}`,{...options,headers:{'Content-Type':'application/json',...options.headers,Authorization:`Bearer ${session.access_token}`}});
  if(!res.ok) throw new Error(`API error ${res.status}: ${await res.text()}`);
  return res.json();
}
