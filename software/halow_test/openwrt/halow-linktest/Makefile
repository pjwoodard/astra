include $(TOPDIR)/rules.mk

PKG_NAME:=halow-linktest
PKG_VERSION:=1
PKG_RELEASE:=1

include $(INCLUDE_DIR)/package.mk

define Package/halow-linktest
  SECTION:=net
  CATEGORY:=Network
  TITLE:=HaLow broadcast link test
endef

define Build/Compile
	$(TARGET_CC) $(TARGET_CPPFLAGS) $(TARGET_CFLAGS) -Wall -Wextra $(TARGET_LDFLAGS) \
		-o $(PKG_BUILD_DIR)/halow_linktest $(PKG_BUILD_DIR)/halow_linktest.c
endef

define Package/halow-linktest/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/halow_linktest $(1)/usr/bin/
endef

$(eval $(call BuildPackage,halow-linktest))
