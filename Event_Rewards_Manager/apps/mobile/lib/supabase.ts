import 'react-native-url-polyfill/auto';
import { createClient, SupabaseClient } from '@supabase/supabase-js';
import * as SecureStore from 'expo-secure-store';
const storage = {
 getItem: (key:string)=>SecureStore.getItemAsync(key),
 setItem: (key:string,value:string)=>SecureStore.setItemAsync(key,value),
 removeItem: (key:string)=>SecureStore.deleteItemAsync(key),
};
let client: SupabaseClient | undefined;
export function supabase(){
 if(!client){
  const url=process.env.EXPO_PUBLIC_SUPABASE_URL, key=process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY;
  if(!url||!key) throw new Error('Configure Expo public Supabase variables');
  client=createClient(url,key,{auth:{storage,autoRefreshToken:true,persistSession:true,detectSessionInUrl:false}});
 }
 return client;
}
export async function api(path:string, options:RequestInit={}){
 const {data:{session}}=await supabase().auth.getSession();
 if(!session) throw new Error('Sign in first');
 const base=process.env.EXPO_PUBLIC_API_URL;
 if(!base) throw new Error('Configure device-reachable EXPO_PUBLIC_API_URL');
 const response=await fetch(`${base}${path}`,{...options,headers:{'Content-Type':'application/json',...options.headers,Authorization:`Bearer ${session.access_token}`}});
 if(!response.ok) throw new Error(`API error ${response.status}: ${await response.text()}`);
 return response.json();
}
