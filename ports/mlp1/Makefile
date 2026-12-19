SHELL := /bin/bash

CC ?= aarch64-buildroot-linux-gnu-gcc
STRIP ?= aarch64-buildroot-linux-gnu-strip
PLATFORM ?= mlp1
BUILD_DIR ?= build/$(PLATFORM)
CATASTROPHE_DIR ?= /workspace/Catastrophe
MLP1_BUILD_PROFILE ?= release
MLP1_FLAGS_MK ?= $(firstword $(wildcard $(or $(TOOLCHAIN_DIR),/opt/xylem-toolchain)/umrk/mlp1-build-flags.mk /workspace/xylem-toolchain/flags/umrk-build-flags.mk ../xylem-toolchain/flags/umrk-build-flags.mk))
ifneq ($(MLP1_FLAGS_MK),)
include $(MLP1_FLAGS_MK)
else
UMRK_MLP1_PROFILE_CFLAGS ?= -O2 -mcpu=cortex-a55 -mtune=cortex-a55 -ffunction-sections -fdata-sections -DNDEBUG
UMRK_MLP1_PROFILE_LDFLAGS ?= -Wl,--gc-sections
endif

SRC := $(shell find src -name '*.c' -print | sort) third_party/qrcodegen.c third_party/civetweb/src/civetweb.c $(CATASTROPHE_DIR)/include/cjson/cJSON.c
HDR := $(shell find include -name '*.h' -print | sort) third_party/civetweb/include/civetweb.h $(CATASTROPHE_DIR)/include/catastrophe.h $(CATASTROPHE_DIR)/include/catastrophe_widgets.h
INCLUDES := -Iinclude -Ithird_party/civetweb/include -I$(CATASTROPHE_DIR)/include -I$(CATASTROPHE_DIR)/include/cjson
PKG_CONFIG ?= pkg-config
SDL_CFLAGS := $(shell $(PKG_CONFIG) --cflags sdl2 SDL2_ttf SDL2_image)
SDL_LDFLAGS := $(shell $(PKG_CONFIG) --libs sdl2 SDL2_ttf SDL2_image)

ifeq ($(PLATFORM),rgdsplus)
PLATFORM_DEFINE := -DPLATFORM_RGDSPLUS
else
PLATFORM_DEFINE := -DPLATFORM_MLP1
endif

CFLAGS := -std=gnu11 $(UMRK_MLP1_PROFILE_CFLAGS) -Wall -Wextra -Wno-unused-parameter \
	$(PLATFORM_DEFINE) -DNO_SSL -DCS_ENABLE_CATASTROPHE_UI -DUSE_WEBSOCKET -DHAVE_POLL \
	$(INCLUDES) $(SDL_CFLAGS)

LDFLAGS := $(UMRK_MLP1_PROFILE_LDFLAGS) $(SDL_LDFLAGS) -lsqlite3 -lpthread -lutil -lm

.PHONY: all clean

all: $(BUILD_DIR)/central-scrutinizer

$(BUILD_DIR)/central-scrutinizer: $(SRC) $(HDR)
	@mkdir -p "$(BUILD_DIR)"
	$(CC) $(CFLAGS) -o "$@" $(SRC) $(LDFLAGS)
	$(STRIP) "$@"

clean:
	rm -rf "$(BUILD_DIR)"
