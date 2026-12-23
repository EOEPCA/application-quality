<template>
  <v-app>
    <VueNotifications
      :reverse="notify.reverse"
      :width="notify.width"
      :position="notify.position"
      :max="notify.max"
      :close-on-click="notify.closeOnClick"
      :pause-on-hover="notify.pauseOnHover"
      :speed="notify.speed"
      :timeout="notify.timeout"
      :clean="notify.clean"
      :ignore-duplicates="notify.ignoreDuplicate"
    />
    <v-app-bar color="primary">
      <v-app-bar-nav-icon @click="rail = !rail"></v-app-bar-nav-icon>
      <v-app-bar-title>{{ settings.instance__name }}</v-app-bar-title>
      <v-spacer></v-spacer>

      <v-btn
        style="padding: 0px"
        min-width="0px"
        v-tooltip:bottom-end="'User Manual (new page)'"
        target="appquality_user_manual"
        :href="settings.user_manual__url"
      >
        <v-icon size="24px" style="min-width: 32px"> mdi-help-box </v-icon>
      </v-btn>

      <v-btn
        v-if="settings.isGrafanaEnabled()"
        style="padding: 0px"
        min-width="0px"
        v-tooltip:bottom-end="'Dashboards (new page)'"
        target="_blank"
        :href="settings.getGrafanaDashboardsURL()"
      >
        <v-icon size="24px" style="min-width: 32px"> mdi-chart-box </v-icon>
      </v-btn>

      <v-btn
        style="padding: 0px"
        min-width="0px"
        v-tooltip:bottom-end="'Source Code (new page)'"
        target="_blank"
        :href="settings.source__url"
      >
        <v-icon size="24px" style="min-width: 32px"> mdi-github </v-icon>
      </v-btn>

      <span
        style="padding-left: 20px"
        class="vuetify-label"
        v-tooltip:bottom-end="authStore.username"
      >
        {{ authStore.firstname }} {{ authStore.lastname }}
      </span>
      <v-chip v-if="authStore.isAdmin" size="small" class="ml-2">
        Admin
      </v-chip>
      <v-chip v-if="authStore.isSuperuser" size="small" class="ml-2">
        Superuser
      </v-chip>
      <v-btn class="ml-2" @click="toggleLogin">{{
        authStore.isLoggedIn ? 'Logout' : 'Login'
      }}</v-btn>
    </v-app-bar>

    <v-navigation-drawer :rail="rail">
      <v-list>
        <!-- Tooltip on a wrapper: a disabled v-list-item ignores pointer events -->
        <div
          v-for="item in menuItems"
          :key="item.title"
          v-tooltip="menuItemTooltip(item)"
        >
          <v-list-item
            :to="item.path"
            :prepend-icon="item.icon"
            :title="item.title"
            :disabled="isMenuItemDisabled(item)"
          />
        </div>
      </v-list>
    </v-navigation-drawer>
    <v-main>
      <v-container>
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
import { useAuthStore } from '@/stores/auth';
import { useSettingsStore } from '@/stores/settings';

export default {
  name: 'App',
  components: {},
  data() {
    return {
      rail: true, // Show only icons in the side menu by default
      isLoggedIn: false,
      menuItems: [
        { title: 'Home', path: '/', icon: 'mdi-home' },
        { title: 'Analysis Tools', path: '/tools', icon: 'mdi-tools' },
        { title: 'Analysis Pipelines', path: '/pipelines', icon: 'mdi-pipe', requiresAuth: true },
        { title: 'Pipelines Executions', path: '/executions', icon: 'mdi-monitor-eye', requiresAuth: true },
        { title: 'Execution Reports', path: '/reports', icon: 'mdi-note-text-outline', requiresAuth: true },
        { title: 'Pipelines Triggers', path: '/triggers', icon: 'mdi-animation-play-outline', requiresAuth: true },
        { title: 'Settings & Tools', path: '/settings', icon: 'mdi-cog' },
      ],
      userDetails: null,
      notify: {
        reverse: false,
        width: '600px',
        position: 'center',
        timeout: 5000, // Default: 400
        max: 5000,
        closeOnClick: true,
        pauseOnHover: true,
        speed: 300,
        clean: false,
        ignoreDuplicates: true,
      },
    };
  },
  setup() {
    const settings = useSettingsStore();
    const authStore = useAuthStore();
    return { settings, authStore };
  },

  mounted() {
    this.settings.fetchSettings();
    this.authStore
      .fetchUserDetails()
      .then((this.userDetails = this.authStore.details));
  },

  methods: {
    isMenuItemDisabled(item) {
      if (item.requiresAuth === true) {
        return !this.authStore.isLoggedIn;
      }
      return false;
    },
    menuItemTooltip(item) {
      const disabled = this.isMenuItemDisabled(item);
      // Outside of rail mode the title is visible: only explain why an entry is disabled
      return {
        text: disabled ? 'Login to access this page' : item.title,
        disabled: !this.rail && !disabled,
      };
    },
    toggleLogin() {
      console.log('Toggle Login. Is logged in:', this.isLoggedIn);
      if (this.authStore.isLoggedIn) {
        this.authStore.logout();
      } else {
        this.authStore.login();
      }
    },
  },
};
</script>

<style>
#app {
  width: 100%;
  display: grid;
  grid-template-columns: 1fr 0fr;
}
</style>
