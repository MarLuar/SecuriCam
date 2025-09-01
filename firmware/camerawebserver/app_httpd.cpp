// Copyright 2015-2016 Espressif Systems (Shanghai) PTE LTD
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.
#include "esp_http_server.h"
#include "esp_timer.h"
#include "esp_camera.h"
#include "img_converters.h"
#include "fb_gfx.h"
#include <EEPROM.h>
#include <ArduinoJson.h>

#include "globals.h"
#include "camera_index.h"
#include "Arduino.h"

// External declarations for Telegram functionality
extern String telegramChatID;  // Legacy - kept for compatibility
extern String ownerTelegramChatID;
extern String policeTelegramChatID;
extern bool telegramEnabled;

// External video recording functions
extern bool isRecording;
extern bool startVideoRecording();
extern bool stopVideoRecording();
extern void saveFrameToVideo(camera_fb_t* fb);

#if defined(ARDUINO_ARCH_ESP32) && defined(CONFIG_ARDUHAL_ESP_LOG)
#include "esp32-hal-log.h"
#endif

// LED FLASH setup
#if defined(LED_GPIO_NUM)
#define CONFIG_LED_MAX_INTENSITY 255

int led_duty = 0;
bool isStreaming = false;

#endif

typedef struct {
  httpd_req_t *req;
  size_t len;
} jpg_chunking_t;

#define PART_BOUNDARY "123456789000000000000987654321"
static const char *_STREAM_CONTENT_TYPE = "multipart/x-mixed-replace;boundary=" PART_BOUNDARY;
static const char *_STREAM_BOUNDARY = "\r\n--" PART_BOUNDARY "\r\n";
static const char *_STREAM_PART = "Content-Type: image/jpeg\r\nContent-Length: %u\r\nX-Timestamp: %d.%06d\r\n\r\n";

httpd_handle_t stream_httpd = NULL;
httpd_handle_t camera_httpd = NULL;

typedef struct {
  size_t size;   //number of values used for filtering
  size_t index;  //current value index
  size_t count;  //value count
  int sum;
  int *values;  //array to be filled with values
} ra_filter_t;

static ra_filter_t ra_filter;

static ra_filter_t *ra_filter_init(ra_filter_t *filter, size_t sample_size) {
  memset(filter, 0, sizeof(ra_filter_t));

  filter->values = (int *)malloc(sample_size * sizeof(int));
  if (!filter->values) {
    return NULL;
  }
  memset(filter->values, 0, sample_size * sizeof(int));

  filter->size = sample_size;
  return filter;
}

#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
static int ra_filter_run(ra_filter_t *filter, int value) {
  if (!filter->values) {
    return value;
  }
  filter->sum -= filter->values[filter->index];
  filter->values[filter->index] = value;
  filter->sum += filter->values[filter->index];
  filter->index++;
  filter->index = filter->index % filter->size;
  if (filter->count < filter->size) {
    filter->count++;
  }
  return filter->sum / filter->count;
}
#endif

#if defined(LED_GPIO_NUM)
void enable_led(bool en) {  // Turn LED On or Off
  int duty = en ? led_duty : 0;
  if (en && isStreaming && (led_duty > CONFIG_LED_MAX_INTENSITY)) {
    duty = CONFIG_LED_MAX_INTENSITY;
  }
  ledcWrite(LED_GPIO_NUM, duty);
  //ledc_set_duty(CONFIG_LED_LEDC_SPEED_MODE, CONFIG_LED_LEDC_CHANNEL, duty);
  //ledc_update_duty(CONFIG_LED_LEDC_SPEED_MODE, CONFIG_LED_LEDC_CHANNEL);
  log_i("Set LED intensity to %d", duty);
}
#endif

static esp_err_t bmp_handler(httpd_req_t *req) {
  camera_fb_t *fb = NULL;
  esp_err_t res = ESP_OK;
#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
  uint64_t fr_start = esp_timer_get_time();
#endif
  fb = esp_camera_fb_get();
  if (!fb) {
    log_e("Camera capture failed");
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }

  httpd_resp_set_type(req, "image/x-windows-bmp");
  httpd_resp_set_hdr(req, "Content-Disposition", "inline; filename=capture.bmp");
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");

  char ts[32];
  snprintf(ts, 32, "%lld.%06ld", fb->timestamp.tv_sec, fb->timestamp.tv_usec);
  httpd_resp_set_hdr(req, "X-Timestamp", (const char *)ts);

  uint8_t *buf = NULL;
  size_t buf_len = 0;
  bool converted = frame2bmp(fb, &buf, &buf_len);
  esp_camera_fb_return(fb);
  if (!converted) {
    log_e("BMP Conversion failed");
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }
  res = httpd_resp_send(req, (const char *)buf, buf_len);
  free(buf);
#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
  uint64_t fr_end = esp_timer_get_time();
#endif
  log_i("BMP: %llums, %uB", (uint64_t)((fr_end - fr_start) / 1000), buf_len);
  return res;
}

static size_t jpg_encode_stream(void *arg, size_t index, const void *data, size_t len) {
  jpg_chunking_t *j = (jpg_chunking_t *)arg;
  if (!index) {
    j->len = 0;
  }
  if (httpd_resp_send_chunk(j->req, (const char *)data, len) != ESP_OK) {
    return 0;
  }
  j->len += len;
  return len;
}

static esp_err_t capture_handler(httpd_req_t *req) {
  camera_fb_t *fb = NULL;
  esp_err_t res = ESP_OK;
#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
  int64_t fr_start = esp_timer_get_time();
#endif

#if defined(LED_GPIO_NUM)
  enable_led(true);
  vTaskDelay(150 / portTICK_PERIOD_MS);  // The LED needs to be turned on ~150ms before the call to esp_camera_fb_get()
  fb = esp_camera_fb_get();              // or it won't be visible in the frame. A better way to do this is needed.
  enable_led(false);
#else
  fb = esp_camera_fb_get();
#endif

  if (!fb) {
    log_e("Camera capture failed");
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }

  httpd_resp_set_type(req, "image/jpeg");
  httpd_resp_set_hdr(req, "Content-Disposition", "inline; filename=capture.jpg");
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");

  char ts[32];
  snprintf(ts, 32, "%lld.%06ld", fb->timestamp.tv_sec, fb->timestamp.tv_usec);
  httpd_resp_set_hdr(req, "X-Timestamp", (const char *)ts);

#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
  size_t fb_len = 0;
#endif
  if (fb->format == PIXFORMAT_JPEG) {
#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
    fb_len = fb->len;
#endif
    res = httpd_resp_send(req, (const char *)fb->buf, fb->len);
  } else {
    jpg_chunking_t jchunk = {req, 0};
    res = frame2jpg_cb(fb, 80, jpg_encode_stream, &jchunk) ? ESP_OK : ESP_FAIL;
    httpd_resp_send_chunk(req, NULL, 0);
#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
    fb_len = jchunk.len;
#endif
  }
  esp_camera_fb_return(fb);
#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
  int64_t fr_end = esp_timer_get_time();
#endif
  log_i("JPG: %uB %ums", (uint32_t)(fb_len), (uint32_t)((fr_end - fr_start) / 1000));
  return res;
}

static esp_err_t stream_handler(httpd_req_t *req) {
  camera_fb_t *fb = NULL;
  struct timeval _timestamp;
  esp_err_t res = ESP_OK;
  size_t _jpg_buf_len = 0;
  uint8_t *_jpg_buf = NULL;
  char *part_buf[128];

  static int64_t last_frame = 0;
  if (!last_frame) {
    last_frame = esp_timer_get_time();
  }

  res = httpd_resp_set_type(req, _STREAM_CONTENT_TYPE);
  if (res != ESP_OK) {
    return res;
  }

  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  httpd_resp_set_hdr(req, "X-Framerate", "60");

#if defined(LED_GPIO_NUM)
  isStreaming = true;
  enable_led(true);
#endif

  while (true) {
    fb = esp_camera_fb_get();
    if (!fb) {
      log_e("Camera capture failed");
      res = ESP_FAIL;
    } else {
      _timestamp.tv_sec = fb->timestamp.tv_sec;
      _timestamp.tv_usec = fb->timestamp.tv_usec;
      if (fb->format != PIXFORMAT_JPEG) {
        bool jpeg_converted = frame2jpg(fb, 80, &_jpg_buf, &_jpg_buf_len);
        esp_camera_fb_return(fb);
        fb = NULL;
        if (!jpeg_converted) {
          log_e("JPEG compression failed");
          res = ESP_FAIL;
        }
      } else {
        _jpg_buf_len = fb->len;
        _jpg_buf = fb->buf;
      }
    }
    if (res == ESP_OK) {
      res = httpd_resp_send_chunk(req, _STREAM_BOUNDARY, strlen(_STREAM_BOUNDARY));
    }
    if (res == ESP_OK) {
      size_t hlen = snprintf((char *)part_buf, 128, _STREAM_PART, _jpg_buf_len, _timestamp.tv_sec, _timestamp.tv_usec);
      res = httpd_resp_send_chunk(req, (const char *)part_buf, hlen);
    }
    if (res == ESP_OK) {
      res = httpd_resp_send_chunk(req, (const char *)_jpg_buf, _jpg_buf_len);
    }
    
    // Save frame to video if recording is active
    if (isRecording && fb) {
      saveFrameToVideo(fb);
    }
    
    if (fb) {
      esp_camera_fb_return(fb);
      fb = NULL;
      _jpg_buf = NULL;
    } else if (_jpg_buf) {
      free(_jpg_buf);
      _jpg_buf = NULL;
    }
    if (res != ESP_OK) {
      log_e("Send frame failed");
      break;
    }
    int64_t fr_end = esp_timer_get_time();

    int64_t frame_time = fr_end - last_frame;
    last_frame = fr_end;

    frame_time /= 1000;
#if ARDUHAL_LOG_LEVEL >= ARDUHAL_LOG_LEVEL_INFO
    uint32_t avg_frame_time = ra_filter_run(&ra_filter, frame_time);
#endif
    log_i(
      "MJPG: %uB %ums (%.1ffps), AVG: %ums (%.1ffps)", (uint32_t)(_jpg_buf_len), (uint32_t)frame_time, 1000.0 / (uint32_t)frame_time, avg_frame_time,
      1000.0 / avg_frame_time
    );
  }

#if defined(LED_GPIO_NUM)
  isStreaming = false;
  enable_led(false);
#endif

  return res;
}

static esp_err_t parse_get(httpd_req_t *req, char **obuf) {
  char *buf = NULL;
  size_t buf_len = 0;

  buf_len = httpd_req_get_url_query_len(req) + 1;
  if (buf_len > 1) {
    buf = (char *)malloc(buf_len);
    if (!buf) {
      httpd_resp_send_500(req);
      return ESP_FAIL;
    }
    if (httpd_req_get_url_query_str(req, buf, buf_len) == ESP_OK) {
      *obuf = buf;
      return ESP_OK;
    }
    free(buf);
  }
  httpd_resp_send_404(req);
  return ESP_FAIL;
}

static esp_err_t cmd_handler(httpd_req_t *req) {
  char *buf = NULL;
  char variable[32];
  char value[32];

  if (parse_get(req, &buf) != ESP_OK) {
    return ESP_FAIL;
  }
  if (httpd_query_key_value(buf, "var", variable, sizeof(variable)) != ESP_OK || httpd_query_key_value(buf, "val", value, sizeof(value)) != ESP_OK) {
    free(buf);
    httpd_resp_send_404(req);
    return ESP_FAIL;
  }
  free(buf);

  int val = atoi(value);
  log_i("%s = %d", variable, val);
  sensor_t *s = esp_camera_sensor_get();
  int res = 0;

  if (!strcmp(variable, "framesize")) {
    if (s->pixformat == PIXFORMAT_JPEG) {
      res = s->set_framesize(s, (framesize_t)val);
    }
  } else if (!strcmp(variable, "quality")) {
    res = s->set_quality(s, val);
  } else if (!strcmp(variable, "contrast")) {
    res = s->set_contrast(s, val);
  } else if (!strcmp(variable, "brightness")) {
    res = s->set_brightness(s, val);
  } else if (!strcmp(variable, "saturation")) {
    res = s->set_saturation(s, val);
  } else if (!strcmp(variable, "gainceiling")) {
    res = s->set_gainceiling(s, (gainceiling_t)val);
  } else if (!strcmp(variable, "colorbar")) {
    res = s->set_colorbar(s, val);
  } else if (!strcmp(variable, "awb")) {
    res = s->set_whitebal(s, val);
  } else if (!strcmp(variable, "agc")) {
    res = s->set_gain_ctrl(s, val);
  } else if (!strcmp(variable, "aec")) {
    res = s->set_exposure_ctrl(s, val);
  } else if (!strcmp(variable, "hmirror")) {
    res = s->set_hmirror(s, val);
  } else if (!strcmp(variable, "vflip")) {
    res = s->set_vflip(s, val);
  } else if (!strcmp(variable, "awb_gain")) {
    res = s->set_awb_gain(s, val);
  } else if (!strcmp(variable, "agc_gain")) {
    res = s->set_agc_gain(s, val);
  } else if (!strcmp(variable, "aec_value")) {
    res = s->set_aec_value(s, val);
  } else if (!strcmp(variable, "aec2")) {
    res = s->set_aec2(s, val);
  } else if (!strcmp(variable, "dcw")) {
    res = s->set_dcw(s, val);
  } else if (!strcmp(variable, "bpc")) {
    res = s->set_bpc(s, val);
  } else if (!strcmp(variable, "wpc")) {
    res = s->set_wpc(s, val);
  } else if (!strcmp(variable, "raw_gma")) {
    res = s->set_raw_gma(s, val);
  } else if (!strcmp(variable, "lenc")) {
    res = s->set_lenc(s, val);
  } else if (!strcmp(variable, "special_effect")) {
    res = s->set_special_effect(s, val);
  } else if (!strcmp(variable, "wb_mode")) {
    res = s->set_wb_mode(s, val);
  } else if (!strcmp(variable, "ae_level")) {
    res = s->set_ae_level(s, val);
  }
#if defined(LED_GPIO_NUM)
  else if (!strcmp(variable, "led_intensity")) {
    led_duty = val;
    if (isStreaming) {
      enable_led(true);
    }
  }
#endif
  // Video Recording Commands
  else if (!strcmp(variable, "start_recording")) {
    if (val == 1) {
      bool success = startVideoRecording();
      res = success ? 0 : -1;
      log_i("Start recording: %s", success ? "SUCCESS" : "FAILED");
    } else {
      res = -1;
    }
  } else if (!strcmp(variable, "stop_recording")) {
    if (val == 1) {
      bool success = stopVideoRecording();
      res = success ? 0 : -1;
      log_i("Stop recording: %s", success ? "SUCCESS" : "FAILED");
    } else {
      res = -1;
    }
  } else {
    log_i("Unknown command: %s", variable);
    res = -1;
  }

  if (res < 0) {
    return httpd_resp_send_500(req);
  }

  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, NULL, 0);
}

static int print_reg(char *p, sensor_t *s, uint16_t reg, uint32_t mask) {
  return sprintf(p, "\"0x%x\":%u,", reg, s->get_reg(s, reg, mask));
}

static esp_err_t status_handler(httpd_req_t *req) {
  static char json_response[1024];

  sensor_t *s = esp_camera_sensor_get();
  char *p = json_response;
  *p++ = '{';

  if (s->id.PID == OV5640_PID || s->id.PID == OV3660_PID) {
    for (int reg = 0x3400; reg < 0x3406; reg += 2) {
      p += print_reg(p, s, reg, 0xFFF);  //12 bit
    }
    p += print_reg(p, s, 0x3406, 0xFF);

    p += print_reg(p, s, 0x3500, 0xFFFF0);  //16 bit
    p += print_reg(p, s, 0x3503, 0xFF);
    p += print_reg(p, s, 0x350a, 0x3FF);   //10 bit
    p += print_reg(p, s, 0x350c, 0xFFFF);  //16 bit

    for (int reg = 0x5480; reg <= 0x5490; reg++) {
      p += print_reg(p, s, reg, 0xFF);
    }

    for (int reg = 0x5380; reg <= 0x538b; reg++) {
      p += print_reg(p, s, reg, 0xFF);
    }

    for (int reg = 0x5580; reg < 0x558a; reg++) {
      p += print_reg(p, s, reg, 0xFF);
    }
    p += print_reg(p, s, 0x558a, 0x1FF);  //9 bit
  } else if (s->id.PID == OV2640_PID) {
    p += print_reg(p, s, 0xd3, 0xFF);
    p += print_reg(p, s, 0x111, 0xFF);
    p += print_reg(p, s, 0x132, 0xFF);
  }

  p += sprintf(p, "\"xclk\":%u,", s->xclk_freq_hz / 1000000);
  p += sprintf(p, "\"pixformat\":%u,", s->pixformat);
  p += sprintf(p, "\"framesize\":%u,", s->status.framesize);
  p += sprintf(p, "\"quality\":%u,", s->status.quality);
  p += sprintf(p, "\"brightness\":%d,", s->status.brightness);
  p += sprintf(p, "\"contrast\":%d,", s->status.contrast);
  p += sprintf(p, "\"saturation\":%d,", s->status.saturation);
  p += sprintf(p, "\"sharpness\":%d,", s->status.sharpness);
  p += sprintf(p, "\"special_effect\":%u,", s->status.special_effect);
  p += sprintf(p, "\"wb_mode\":%u,", s->status.wb_mode);
  p += sprintf(p, "\"awb\":%u,", s->status.awb);
  p += sprintf(p, "\"awb_gain\":%u,", s->status.awb_gain);
  p += sprintf(p, "\"aec\":%u,", s->status.aec);
  p += sprintf(p, "\"aec2\":%u,", s->status.aec2);
  p += sprintf(p, "\"ae_level\":%d,", s->status.ae_level);
  p += sprintf(p, "\"aec_value\":%u,", s->status.aec_value);
  p += sprintf(p, "\"agc\":%u,", s->status.agc);
  p += sprintf(p, "\"agc_gain\":%u,", s->status.agc_gain);
  p += sprintf(p, "\"gainceiling\":%u,", s->status.gainceiling);
  p += sprintf(p, "\"bpc\":%u,", s->status.bpc);
  p += sprintf(p, "\"wpc\":%u,", s->status.wpc);
  p += sprintf(p, "\"raw_gma\":%u,", s->status.raw_gma);
  p += sprintf(p, "\"lenc\":%u,", s->status.lenc);
  p += sprintf(p, "\"hmirror\":%u,", s->status.hmirror);
  p += sprintf(p, "\"vflip\":%u,", s->status.vflip);
  p += sprintf(p, "\"dcw\":%u,", s->status.dcw);
  p += sprintf(p, "\"colorbar\":%u", s->status.colorbar);
#if defined(LED_GPIO_NUM)
  p += sprintf(p, ",\"led_intensity\":%u", led_duty);
#else
  p += sprintf(p, ",\"led_intensity\":%d", -1);
#endif
  *p++ = '}';
  *p++ = 0;
  httpd_resp_set_type(req, "application/json");
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, json_response, strlen(json_response));
}

static esp_err_t xclk_handler(httpd_req_t *req) {
  char *buf = NULL;
  char _xclk[32];

  if (parse_get(req, &buf) != ESP_OK) {
    return ESP_FAIL;
  }
  if (httpd_query_key_value(buf, "xclk", _xclk, sizeof(_xclk)) != ESP_OK) {
    free(buf);
    httpd_resp_send_404(req);
    return ESP_FAIL;
  }
  free(buf);

  int xclk = atoi(_xclk);
  log_i("Set XCLK: %d MHz", xclk);

  sensor_t *s = esp_camera_sensor_get();
  int res = s->set_xclk(s, LEDC_TIMER_0, xclk);
  if (res) {
    return httpd_resp_send_500(req);
  }

  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, NULL, 0);
}

static esp_err_t reg_handler(httpd_req_t *req) {
  char *buf = NULL;
  char _reg[32];
  char _mask[32];
  char _val[32];

  if (parse_get(req, &buf) != ESP_OK) {
    return ESP_FAIL;
  }
  if (httpd_query_key_value(buf, "reg", _reg, sizeof(_reg)) != ESP_OK || httpd_query_key_value(buf, "mask", _mask, sizeof(_mask)) != ESP_OK
      || httpd_query_key_value(buf, "val", _val, sizeof(_val)) != ESP_OK) {
    free(buf);
    httpd_resp_send_404(req);
    return ESP_FAIL;
  }
  free(buf);

  int reg = atoi(_reg);
  int mask = atoi(_mask);
  int val = atoi(_val);
  log_i("Set Register: reg: 0x%02x, mask: 0x%02x, value: 0x%02x", reg, mask, val);

  sensor_t *s = esp_camera_sensor_get();
  int res = s->set_reg(s, reg, mask, val);
  if (res) {
    return httpd_resp_send_500(req);
  }

  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, NULL, 0);
}

static esp_err_t greg_handler(httpd_req_t *req) {
  char *buf = NULL;
  char _reg[32];
  char _mask[32];

  if (parse_get(req, &buf) != ESP_OK) {
    return ESP_FAIL;
  }
  if (httpd_query_key_value(buf, "reg", _reg, sizeof(_reg)) != ESP_OK || httpd_query_key_value(buf, "mask", _mask, sizeof(_mask)) != ESP_OK) {
    free(buf);
    httpd_resp_send_404(req);
    return ESP_FAIL;
  }
  free(buf);

  int reg = atoi(_reg);
  int mask = atoi(_mask);
  sensor_t *s = esp_camera_sensor_get();
  int res = s->get_reg(s, reg, mask);
  if (res < 0) {
    return httpd_resp_send_500(req);
  }
  log_i("Get Register: reg: 0x%02x, mask: 0x%02x, value: 0x%02x", reg, mask, res);

  char buffer[20];
  const char *val = itoa(res, buffer, 10);
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, val, strlen(val));
}

static int parse_get_var(char *buf, const char *key, int def) {
  char _int[16];
  if (httpd_query_key_value(buf, key, _int, sizeof(_int)) != ESP_OK) {
    return def;
  }
  return atoi(_int);
}

static esp_err_t pll_handler(httpd_req_t *req) {
  char *buf = NULL;

  if (parse_get(req, &buf) != ESP_OK) {
    return ESP_FAIL;
  }

  int bypass = parse_get_var(buf, "bypass", 0);
  int mul = parse_get_var(buf, "mul", 0);
  int sys = parse_get_var(buf, "sys", 0);
  int root = parse_get_var(buf, "root", 0);
  int pre = parse_get_var(buf, "pre", 0);
  int seld5 = parse_get_var(buf, "seld5", 0);
  int pclken = parse_get_var(buf, "pclken", 0);
  int pclk = parse_get_var(buf, "pclk", 0);
  free(buf);

  log_i("Set Pll: bypass: %d, mul: %d, sys: %d, root: %d, pre: %d, seld5: %d, pclken: %d, pclk: %d", bypass, mul, sys, root, pre, seld5, pclken, pclk);
  sensor_t *s = esp_camera_sensor_get();
  int res = s->set_pll(s, bypass, mul, sys, root, pre, seld5, pclken, pclk);
  if (res) {
    return httpd_resp_send_500(req);
  }

  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, NULL, 0);
}

static esp_err_t win_handler(httpd_req_t *req) {
  char *buf = NULL;

  if (parse_get(req, &buf) != ESP_OK) {
    return ESP_FAIL;
  }

  int startX = parse_get_var(buf, "sx", 0);
  int startY = parse_get_var(buf, "sy", 0);
  int endX = parse_get_var(buf, "ex", 0);
  int endY = parse_get_var(buf, "ey", 0);
  int offsetX = parse_get_var(buf, "offx", 0);
  int offsetY = parse_get_var(buf, "offy", 0);
  int totalX = parse_get_var(buf, "tx", 0);
  int totalY = parse_get_var(buf, "ty", 0);  // codespell:ignore totaly
  int outputX = parse_get_var(buf, "ox", 0);
  int outputY = parse_get_var(buf, "oy", 0);
  bool scale = parse_get_var(buf, "scale", 0) == 1;
  bool binning = parse_get_var(buf, "binning", 0) == 1;
  free(buf);

  log_i(
    "Set Window: Start: %d %d, End: %d %d, Offset: %d %d, Total: %d %d, Output: %d %d, Scale: %u, Binning: %u", startX, startY, endX, endY, offsetX, offsetY,
    totalX, totalY, outputX, outputY, scale, binning  // codespell:ignore totaly
  );
  sensor_t *s = esp_camera_sensor_get();
  int res = s->set_res_raw(s, startX, startY, endX, endY, offsetX, offsetY, totalX, totalY, outputX, outputY, scale, binning);  // codespell:ignore totaly
  if (res) {
    return httpd_resp_send_500(req);
  }

  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, NULL, 0);
}

// Debug endpoint to check current system status
static esp_err_t debug_status_handler(httpd_req_t *req) {
  char json_response[512];
  
  // Get current system status
  const char* stateNames[] = {"IDLE", "PIR_SETTLING", "MOTION_DETECTED", "AWAITING_USER_INPUT", "ALARM_ACTIVE"};
  const char* currentStateName = (currentState >= 0 && currentState <= 4) ? stateNames[currentState] : "UNKNOWN";
  
  sprintf(json_response, 
    "{"
    "\"motionAlertPending\":%s,"
    "\"currentState\":%d,"
    "\"currentStateName\":\"%s\","
    "\"motionDetectedTime\":%lu,"
    "\"currentTime\":%lu,"
    "\"USER_RESPONSE_TIMEOUT\":%d,"
    "\"timeRemaining\":%ld"
    "}",
    motionAlertPending ? "true" : "false",
    currentState,
    currentStateName,
    motionDetectedTime,
    millis(),
    USER_RESPONSE_TIMEOUT,
    (currentState == AWAITING_USER_INPUT) ? 
      (long)(USER_RESPONSE_TIMEOUT - (millis() - motionDetectedTime)) : -1
  );
  
  log_i("🔍 Debug status requested: %s", json_response);
  
  httpd_resp_set_type(req, "application/json");
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, json_response, strlen(json_response));
}

// Motion alert polling endpoint for Android app
static esp_err_t motion_alert_handler(httpd_req_t *req) {
  
  char json_response[256];
  
  bool hasAlert = false;
  bool timeoutExpired = false;
  
  // Check if there's a pending motion alert and system is awaiting user input
  if (motionAlertPending && currentState == AWAITING_USER_INPUT) {
    hasAlert = true;
    
    // Check if timeout has expired
    unsigned long currentTime = millis();
    if (currentTime - motionDetectedTime > USER_RESPONSE_TIMEOUT) {
      timeoutExpired = true;
      motionAlertPending = false; // Clear the alert if timeout expired
      log_i("Motion alert timeout expired - clearing alert");
    }
  } else if (motionAlertPending && currentState != AWAITING_USER_INPUT) {
    // Clear stale alerts if system state changed
    motionAlertPending = false;
    log_i("Clearing stale motion alert - system state changed");
  }
  
  // Create JSON response
  sprintf(json_response, 
    "{\"motion_alert\":%s,\"timeout_expired\":%s,\"timestamp\":%lu}",
    hasAlert ? "true" : "false",
    timeoutExpired ? "true" : "false",
    millis()
  );
  
  if (hasAlert && !timeoutExpired) {
    log_i("📱 Motion alert polled by Android app - alert active");
  }
  
  httpd_resp_set_type(req, "application/json");
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, json_response, strlen(json_response));
}

// Motion response handler for Android app to send user response
static esp_err_t motion_response_handler(httpd_req_t *req) {
  
  // Allocate larger buffer and initialize to zero
  char *buf = (char *)malloc(512);
  if (!buf) {
    log_e("Failed to allocate memory for motion response");
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }
  
  memset(buf, 0, 512); // Initialize buffer to zero
  
  // Get content length to validate payload size
  size_t content_length = httpd_req_get_hdr_value_len(req, "Content-Length");
  if (content_length > 500) {
    log_e("Motion response payload too large: %d bytes", content_length);
    free(buf);
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }
  
  int received = httpd_req_recv(req, buf, 511); // Leave space for null terminator
  
  if (received <= 0) {
    log_e("Failed to receive motion response data: %d", received);
    free(buf);
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }
  
  // Ensure null termination
  buf[received] = 0;
  
  log_i("📱 Motion response from Android (%d bytes): %s", received, buf);
  
  // Validate JSON format before processing
  if (buf[0] != '{' || buf[received-1] != '}') {
    log_e("Invalid JSON format in motion response");
    free(buf);
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }
  
  // Clear the motion alert flag immediately
  motionAlertPending = false;
  
  // Parse the response with safer string search
  bool isIntruder = false;
  bool responseValid = false;
  
  // Look for intruder indicators
  if (strstr(buf, "\"known\":false") != NULL || strstr(buf, "\"intruder\":true") != NULL) {
    isIntruder = true;
    responseValid = true;
    log_i("📱 Android app says: INTRUDER!");
  } 
  // Look for known person indicators
  else if (strstr(buf, "\"known\":true") != NULL || strstr(buf, "\"intruder\":false") != NULL) {
    isIntruder = false;
    responseValid = true;
    log_i("📱 Android app says: Known person");
  }
  
  // Free the buffer before processing (to avoid memory issues during function calls)
  free(buf);
  buf = NULL;
  
  if (!responseValid) {
    log_e("Invalid motion response format - no valid known/intruder field found");
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }
  
  // Add a small delay to ensure HTTP response is sent before processing
  // This prevents any potential issues with the HTTP stack during security system state changes
  httpd_resp_set_type(req, "application/json");
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  esp_err_t resp_result = httpd_resp_send(req, "{\"status\":\"success\",\"message\":\"Response processed\"}", 48);
  
  // Small delay to ensure HTTP response completes before heavy processing
  vTaskDelay(pdMS_TO_TICKS(10));
  
  // Only process if system is still awaiting input
  if (currentState == AWAITING_USER_INPUT) {
    log_i("🔧 Processing motion response: %s", isIntruder ? "INTRUDER" : "KNOWN PERSON");
    
    // Call the appropriate handler with error checking
    if (isIntruder) {
      log_i("🔧 About to call handleIntruderConfirmed()");
      handleIntruderConfirmed();
      log_i("🔧 handleIntruderConfirmed() completed");
    } else {
      log_i("🔧 About to call handleKnownPerson()");
      handleKnownPerson();
      log_i("🔧 handleKnownPerson() completed");
    }
  } else {
    log_w("Motion response received but system no longer awaiting input (current state: %d)", currentState);
  }
  
  return resp_result;
}

// GET settings endpoint to return current settings to Android app
static esp_err_t get_settings_handler(httpd_req_t *req) {
  log_i("📱 GET Settings request received");
  
  char json_response[512];
  
  // Build JSON response with current settings
  sprintf(json_response, 
    "{"
    "\"wifi_ssid\":\"\","  // Don't return actual WiFi credentials for security
    "\"wifi_password\":\"\","
    "\"owner_number\":\"\","  // Don't return actual phone numbers for security
    "\"police_number\":\"\","
    "\"owner_telegram_chat_id\":\"%s\","
    "\"police_telegram_chat_id\":\"%s\","
    "\"telegram_enabled\":%s"
    "}",
    ownerTelegramChatID.c_str(),
    policeTelegramChatID.c_str(),
    telegramEnabled ? "true" : "false"
  );
  
  log_i("📱 Returning current settings: %s", json_response);
  
  httpd_resp_set_type(req, "application/json");
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, json_response, strlen(json_response));
}

// POST settings endpoint for Android app to update ESP32 configuration
static esp_err_t settings_handler(httpd_req_t *req) {
  log_i("🔧 SETTINGS REQUEST RECEIVED!");
  
  char buf[512];
  int received = httpd_req_recv(req, buf, sizeof(buf) - 1);
  
  if (received <= 0) {
    log_e("❌ Failed to receive settings data - received: %d", received);
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }
  
  buf[received] = 0; // Null terminate
  log_i("📱 Received settings from Android (%d bytes): %s", received, buf);
  
  // Parse JSON settings - simple string search for now
  // In a production system, you'd use a proper JSON parser
  
  // Extract WiFi SSID
  char *ssid_start = strstr(buf, "\"wifi_ssid\":\"");
  if (ssid_start) {
    ssid_start += 13; // Skip '"wifi_ssid":"'
    char *ssid_end = strchr(ssid_start, '"');
    if (ssid_end) {
      int ssid_len = ssid_end - ssid_start;
      if (ssid_len > 0 && ssid_len < 64) {
        char wifi_ssid[64];
        strncpy(wifi_ssid, ssid_start, ssid_len);
        wifi_ssid[ssid_len] = 0;
        log_i("📶 WiFi SSID: %s", wifi_ssid);
        // TODO: Store in EEPROM/preferences
      }
    }
  }
  
  // Extract WiFi Password
  char *pass_start = strstr(buf, "\"wifi_password\":\"");
  if (pass_start) {
    pass_start += 17; // Skip '"wifi_password":"'
    char *pass_end = strchr(pass_start, '"');
    if (pass_end) {
      int pass_len = pass_end - pass_start;
      if (pass_len > 0 && pass_len < 64) {
        char wifi_password[64];
        strncpy(wifi_password, pass_start, pass_len);
        wifi_password[pass_len] = 0;
        log_i("🔑 WiFi Password: [REDACTED] (length: %d)", pass_len);
        // TODO: Store in EEPROM/preferences
      }
    }
  }
  
  // Extract Owner Number
  char *owner_start = strstr(buf, "\"owner_number\":\"");
  if (owner_start) {
    owner_start += 16; // Skip '"owner_number":"'
    char *owner_end = strchr(owner_start, '"');
    if (owner_end) {
      int owner_len = owner_end - owner_start;
      if (owner_len > 0 && owner_len < 32) {
        char owner_number[32];
        strncpy(owner_number, owner_start, owner_len);
        owner_number[owner_len] = 0;
        log_i("📞 Owner Number: %s", owner_number);
        // TODO: Store in EEPROM/preferences
      }
    }
  }
  
  // Extract Police Number
  char *police_start = strstr(buf, "\"police_number\":\"");
  if (police_start) {
    police_start += 17; // Skip '"police_number":"'
    char *police_end = strchr(police_start, '"');
    if (police_end) {
      int police_len = police_end - police_start;
      if (police_len > 0 && police_len < 32) {
        char police_number[32];
        strncpy(police_number, police_start, police_len);
        police_number[police_len] = 0;
        log_i("🚔 Police Number: %s", police_number);
        // TODO: Store in EEPROM/preferences
      }
    }
  }
  
  // Extract Telegram Chat ID for Owner
  char *telegram_owner_start = strstr(buf, "\"owner_telegram_chat_id\":\"");
  if (telegram_owner_start) {
    telegram_owner_start += 25; // Skip '"owner_telegram_chat_id":"'
    char *telegram_end = strchr(telegram_owner_start, '"');
    if (telegram_end) {
      int telegram_len = telegram_end - telegram_owner_start;
      if (telegram_len > 0 && telegram_len < 32) {
        char telegram_chat_id[32];
        strncpy(telegram_chat_id, telegram_owner_start, telegram_len);
        telegram_chat_id[telegram_len] = 0;
        log_i("📱 Owner Telegram Chat ID: %s", telegram_chat_id);
        
        // Update the global variable
        ownerTelegramChatID = String(telegram_chat_id);
        log_i("✅ Owner Telegram Chat ID updated");
      }
    }
  }
  
  // Extract Telegram Chat ID for Police
  char *telegram_police_start = strstr(buf, "\"police_telegram_chat_id\":\"");
  if (telegram_police_start) {
    telegram_police_start += 26; // Skip '"police_telegram_chat_id":"'
    char *telegram_end = strchr(telegram_police_start, '"');
    if (telegram_end) {
      int telegram_len = telegram_end - telegram_police_start;
      if (telegram_len > 0 && telegram_len < 32) {
        char telegram_chat_id[32];
        strncpy(telegram_chat_id, telegram_police_start, telegram_len);
        telegram_chat_id[telegram_len] = 0;
        log_i("📱 Police Telegram Chat ID: %s", telegram_chat_id);
        
        // Update the global variable
        policeTelegramChatID = String(telegram_chat_id);
        log_i("✅ Police Telegram Chat ID updated");
      }
    }
  }
  
  // Extract Telegram Enable/Disable setting
  char *telegram_enabled_str = strstr(buf, "\"telegram_enabled\":");
  if (telegram_enabled_str) {
    // Advance to the value
    telegram_enabled_str += 18; // Skip '"telegram_enabled":'
    // Check if it's true or false
    if (strncmp(telegram_enabled_str, "true", 4) == 0) {
      telegramEnabled = true;
      log_i("📱 Telegram notifications ENABLED");
    } else if (strncmp(telegram_enabled_str, "false", 5) == 0) {
      telegramEnabled = false;
      log_i("📱 Telegram notifications DISABLED");
    }
  }
  
  log_i("✅ Settings updated successfully");
  
  httpd_resp_set_type(req, "application/json");
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  return httpd_resp_send(req, "{\"status\":\"success\",\"message\":\"Settings updated\"}", 48);
}

static esp_err_t index_handler(httpd_req_t *req) {
  httpd_resp_set_type(req, "text/html");
  httpd_resp_set_hdr(req, "Content-Encoding", "gzip");
  sensor_t *s = esp_camera_sensor_get();
  if (s != NULL) {
    if (s->id.PID == OV3660_PID) {
      return httpd_resp_send(req, (const char *)index_ov3660_html_gz, index_ov3660_html_gz_len);
    } else if (s->id.PID == OV5640_PID) {
      return httpd_resp_send(req, (const char *)index_ov5640_html_gz, index_ov5640_html_gz_len);
    } else {
      return httpd_resp_send(req, (const char *)index_ov2640_html_gz, index_ov2640_html_gz_len);
    }
  } else {
    log_e("Camera sensor not found");
    return httpd_resp_send_500(req);
  }
}

void startCameraServer() {
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();
  config.max_uri_handlers = 20;  // Increased to accommodate all endpoints

  httpd_uri_t index_uri = {
    .uri = "/",
    .method = HTTP_GET,
    .handler = index_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t status_uri = {
    .uri = "/status",
    .method = HTTP_GET,
    .handler = status_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t cmd_uri = {
    .uri = "/control",
    .method = HTTP_GET,
    .handler = cmd_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t capture_uri = {
    .uri = "/capture",
    .method = HTTP_GET,
    .handler = capture_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t stream_uri = {
    .uri = "/stream",
    .method = HTTP_GET,
    .handler = stream_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t bmp_uri = {
    .uri = "/bmp",
    .method = HTTP_GET,
    .handler = bmp_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t xclk_uri = {
    .uri = "/xclk",
    .method = HTTP_GET,
    .handler = xclk_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t reg_uri = {
    .uri = "/reg",
    .method = HTTP_GET,
    .handler = reg_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t greg_uri = {
    .uri = "/greg",
    .method = HTTP_GET,
    .handler = greg_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t pll_uri = {
    .uri = "/pll",
    .method = HTTP_GET,
    .handler = pll_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };

  httpd_uri_t win_uri = {
    .uri = "/resolution",
    .method = HTTP_GET,
    .handler = win_handler,
    .user_ctx = NULL
#ifdef CONFIG_HTTPD_WS_SUPPORT
    ,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
#endif
  };
  
  // POST Settings endpoint for Android app
  httpd_uri_t settings_uri = {
    .uri = "/settings",
    .method = HTTP_POST,
    .handler = settings_handler,
    .user_ctx = NULL
  };
  
  // GET Settings endpoint for Android app
  httpd_uri_t get_settings_uri = {
    .uri = "/settings",
    .method = HTTP_GET,
    .handler = get_settings_handler,
    .user_ctx = NULL
  };
  
  // Motion alert polling endpoint for Android app
  httpd_uri_t motion_alert_uri = {
    .uri = "/motion_alert",
    .method = HTTP_GET,
    .handler = motion_alert_handler,
    .user_ctx = NULL
  };
  
  // Motion response endpoint for Android app
  httpd_uri_t motion_response_uri = {
    .uri = "/motion_response",
    .method = HTTP_POST,
    .handler = motion_response_handler,
    .user_ctx = NULL
  };
  
  // Debug endpoint to check system status
  httpd_uri_t debug_status_uri = {
    .uri = "/debug_status",
    .method = HTTP_GET,
    .handler = debug_status_handler,
    .user_ctx = NULL
  };

  ra_filter_init(&ra_filter, 20);

  log_i("Starting web server on port: '%d'", config.server_port);
  if (httpd_start(&camera_httpd, &config) == ESP_OK) {
    httpd_register_uri_handler(camera_httpd, &index_uri);
    httpd_register_uri_handler(camera_httpd, &cmd_uri);
    httpd_register_uri_handler(camera_httpd, &status_uri);
    httpd_register_uri_handler(camera_httpd, &capture_uri);
    httpd_register_uri_handler(camera_httpd, &bmp_uri);

    httpd_register_uri_handler(camera_httpd, &xclk_uri);
    httpd_register_uri_handler(camera_httpd, &reg_uri);
    httpd_register_uri_handler(camera_httpd, &greg_uri);
    httpd_register_uri_handler(camera_httpd, &pll_uri);
    httpd_register_uri_handler(camera_httpd, &win_uri);
    
    // Register settings endpoints
    httpd_register_uri_handler(camera_httpd, &settings_uri);
    log_i("✅ Registered POST /settings endpoint");
    
    httpd_register_uri_handler(camera_httpd, &get_settings_uri);
    log_i("✅ Registered GET /settings endpoint");
    
    // Register motion alert endpoints
    httpd_register_uri_handler(camera_httpd, &motion_alert_uri);
    log_i("✅ Registered /motion_alert endpoint");
    
    httpd_register_uri_handler(camera_httpd, &motion_response_uri);
    log_i("✅ Registered /motion_response endpoint");
    
    // Register debug endpoint
    httpd_register_uri_handler(camera_httpd, &debug_status_uri);
    log_i("✅ Registered /debug_status endpoint");
  }

  config.server_port += 1;
  config.ctrl_port += 1;
  log_i("Starting stream server on port: '%d'", config.server_port);
  if (httpd_start(&stream_httpd, &config) == ESP_OK) {
    httpd_register_uri_handler(stream_httpd, &stream_uri);
  }
}

void setupLedFlash() {
#if defined(LED_GPIO_NUM)
  ledcAttach(LED_GPIO_NUM, 5000, 8);
#else
  log_i("LED flash is disabled -> LED_GPIO_NUM undefined");
#endif
}
