#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define SCREEN_WIDTH 128  // OLED display width, in pixels
#define SCREEN_HEIGHT 64  // OLED display height, in pixels

#define OLED_RESET -1  // Reset pin (not used)
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

String crowdLevel = "LOW"; // Default crowd level

void setup() {
    Serial.begin(9600);
    
    // Initialize OLED display
    if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {  
        Serial.println("SSD1306 allocation failed");
        for (;;);
    }
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(10, 20);
    display.print("Waiting...");
    display.display();
}

void loop() {
    if (Serial.available() > 0) {
        crowdLevel = Serial.readStringUntil('\n');
        crowdLevel.trim();
        updateDisplay(crowdLevel);
    }
}

void updateDisplay(String level) {
    display.clearDisplay();

    // Set emoji and text based on crowd level
    String emoji;
    if (level == "LOW") {
        emoji = ":)";       // Happy face for low crowd
        crowdLevel = "LOW CROWD";
    } else if (level == "MODERATE") {
        emoji = ":|";       // Neutral face for moderate crowd
        crowdLevel = "MODERATE CROWD";
    } else if (level == "HIGH") {
        emoji = ":(";       // Sad face for high crowd
        crowdLevel = "HIGH CROWD";
    } else {
        emoji = "?";        // Unknown input
        crowdLevel = "UNKNOWN";
    }

    // Display Emoji (ASCII)
    display.setTextSize(2);
    display.setCursor(45, 10);
    display.print(emoji);

    // Display Crowd Level Text
    display.setTextSize(1);
    display.setCursor(20, 40);
    display.print(crowdLevel);

    display.display();
}
