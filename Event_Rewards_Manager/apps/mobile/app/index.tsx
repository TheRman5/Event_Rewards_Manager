import {useEffect,useState} from 'react';
import {View,Text,TextInput,Button,ScrollView,StyleSheet,Alert} from 'react-native';
import {supabase,api} from '../lib/supabase';
import {reportCurrentLocation} from '../lib/location';

type Event={id:string;name:string;venue_name:string;start_time:string;end_time:string;status:string};
export default function Home(){
 const [email,setEmail]=useState(''),[password,setPassword]=useState('');
 const [signed,setSigned]=useState(false),[events,setEvents]=useState<Event[]>([]),[balance,setBalance]=useState(0);
 const [error,setError]=useState('');
 useEffect(()=>{try{supabase().auth.getSession().then(({data})=>setSigned(!!data.session));}catch(e){setError(String(e));}},[]);
 useEffect(()=>{if(signed)void refresh();},[signed]);
 async function refresh(){try{const [e,p]=await Promise.all([api('/api/v1/events'),api('/api/v1/points/balance')]);setEvents(e);setBalance(p.balance);setError('');}catch(e){setError(String(e));}}
 async function signin(){try{const {error}=await supabase().auth.signInWithPassword({email,password});if(error)throw error;setSigned(true);}catch(e){setError(String(e));}}
 async function signup(){try{const {error}=await supabase().auth.signUp({email,password});if(error)throw error;Alert.alert('Registration','Check your email to verify your account. Organization onboarding is required before events appear.');}catch(e){setError(String(e));}}
 async function sendLocation(id:string){try{const result=await reportCurrentLocation(id);Alert.alert('Location received',`Inside polygon: ${result.inside_polygon}. This does not award a point.`);}catch(e){setError(String(e));}}
 return <ScrollView contentContainerStyle={styles.page}>
 <Text style={styles.title}>Event Tracking</Text>{!!error&&<Text style={styles.error}>{error}</Text>}
 {!signed?<View style={styles.card}><Text style={styles.heading}>Student login</Text><TextInput style={styles.input} value={email} onChangeText={setEmail} placeholder="Email" keyboardType="email-address" autoCapitalize="none"/><TextInput style={styles.input} value={password} onChangeText={setPassword} placeholder="Password" secureTextEntry/><Button title="Sign in" onPress={signin}/><View style={styles.space}/><Button title="Register" onPress={signup}/></View>
 :<><View style={styles.card}><Text style={styles.heading}>Your point bank</Text><Text style={styles.points}>{balance} points</Text><Button title="Refresh" onPress={refresh}/></View><Text style={styles.heading}>Upcoming and active events</Text>{events.length===0&&<Text>No published events found.</Text>}{events.map(e=><View key={e.id} style={styles.card}><Text style={styles.heading}>{e.name}</Text><Text>{e.venue_name}</Text><Text>{new Date(e.start_time).toLocaleString()}</Text><Text>Status: {e.status}</Text>{e.status==='active'&&<Button title="Send foreground GPS sample (test)" onPress={()=>sendLocation(e.id)}/>}</View>)}<Button title="Sign out" onPress={async()=>{await supabase().auth.signOut();setSigned(false);setEvents([]);}}/></>}
 <Text style={styles.note}>Starter only: automatic background geofence tracking and point distribution are not implemented.</Text>
 </ScrollView>;
}
const styles=StyleSheet.create({page:{padding:20,backgroundColor:'#f2f5fa',flexGrow:1},title:{fontSize:28,fontWeight:'700',color:'#173b60',marginBottom:18},heading:{fontWeight:'700',fontSize:17,marginBottom:8},card:{padding:18,backgroundColor:'#fff',borderRadius:12,marginBottom:14},points:{fontSize:30,color:'#1764b4',fontWeight:'700',marginBottom:12},input:{backgroundColor:'#f8fafc',padding:12,marginVertical:7,borderWidth:1,borderColor:'#c5ceda',borderRadius:7},space:{height:12},error:{color:'#bd2418',marginBottom:14},note:{color:'#69798a',marginTop:24}});
