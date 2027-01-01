import * as Location from 'expo-location';
import { api } from './supabase';

/** Foreground proof of concept, not automatic background attendance. */
export async function reportCurrentLocation(eventId:string){
 const permission=await Location.requestForegroundPermissionsAsync();
 if(permission.status!=='granted') throw new Error('Foreground location permission denied');
 const result=await Location.getCurrentPositionAsync({accuracy:Location.Accuracy.High});
 const {latitude,longitude,accuracy}=result.coords;
 if(!accuracy || accuracy<=0) throw new Error('No reliable GPS uncertainty supplied');
 return api('/api/v1/attendance/location',{method:'POST',body:JSON.stringify({
   event_id:eventId, latitude, longitude, accuracy_meters:accuracy,
   captured_at:new Date(result.timestamp).toISOString(),
 })});
}
