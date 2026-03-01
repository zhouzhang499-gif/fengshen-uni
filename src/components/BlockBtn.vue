<template>
  <button 
    class="w-full py-4 px-6 mb-3 text-base font-mono border border-white/20 bg-transparent active:bg-white/5 transition-all text-white hover:bg-white hover:text-black"
    @click="$emit('click')"
  >
    <slot></slot>
  </button>
</template>

<script setup>
defineEmits(['click']);
</script>
