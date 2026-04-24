<template>
  <div id="app">
    <router-view v-if="$route.meta.requiresAuth" />
    <router-view v-else />
  </div>
</template>

<script setup>
// App 组件
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'PingFang SC', 'Helvetica Neue', Arial, sans-serif;
}

#app {
  min-height: 100vh;
}
</style>
