#include <Arduino.h>
#include <SoftwareSerial.h>
#include "bluetooth.h"

#define BT_RX   2     // Arduino RX <- HC-05 TX
#define BT_TX   3     // Arduino TX -> HC-05 RX (use voltage divider, 5V -> 3.3V)
#define BT_BAUD 9600  // HC-05 default in slave mode

static SoftwareSerial bt(BT_RX, BT_TX);

void btBegin(){
  bt.begin(BT_BAUD);
}

void btSendDistance(float distance){
  bt.print("{\"d\":");
  if (distance < 0){
    bt.print("null");
  } else {
    bt.print(distance, 1);
  }
  bt.println("}");
}
