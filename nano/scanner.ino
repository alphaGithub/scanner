#include "bluetooth.h"

#define TRIG_PIN 9
#define ECHO_PIN 10

#define SOUND_SPEED   0.0343 // cm/us
#define MAX_DISTANCE  400    // cm
#define MIN_DISTANCE  2      // cm
#define MEASURE_DELAY 200    // ms b/w measurements
#define SAMPLES       5      // median filter window
#define SAMPLE_DELAY  10     // ms b/w sub-samples (let echo settle)

void setup(){
    pinMode(TRIG_PIN,OUTPUT);
    pinMode(ECHO_PIN,INPUT);
    Serial.begin(9600);
    btBegin();
    Serial.println("[msg] >>> starting ...");
}

float readOnce(){
  // clear trigger pin
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);

  // send 10us pulse to trigger
  digitalWrite(TRIG_PIN,HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN,LOW);

  long duration = pulseIn(ECHO_PIN,HIGH,30000);
  if (duration == 0) return -1;

  float d = (duration * SOUND_SPEED) / 2.0;
  if (d < MIN_DISTANCE || d > MAX_DISTANCE) return -1;
  return d;
}

float getDistance(){
  float samples[SAMPLES];
  int count = 0;

  for (int i = 0; i < SAMPLES; i++){
    float d = readOnce();
    if (d > 0) samples[count++] = d;
    delay(SAMPLE_DELAY);
  }

  if (count == 0) return -1;

  // insertion sort the valid samples
  for (int i = 1; i < count; i++){
    float key = samples[i];
    int j = i - 1;
    while (j >= 0 && samples[j] > key){
      samples[j+1] = samples[j];
      j--;
    }
    samples[j+1] = key;
  }

  return samples[count / 2];
}
void loop(){
  float distance = getDistance();
  if(distance == -1){
    Serial.println("[msg] >>> OUT OF RANGE");
  }
  else{
    Serial.println(distance,1);
  }
  btSendDistance(distance);
  delay(MEASURE_DELAY);
}
