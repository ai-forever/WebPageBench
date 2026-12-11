<template>
  <GuestAltLayout>
    <template #adults="{ room, index }">
      <select class="compact-select" :value="room.adults" @change="onChange(index, $event)">
        <option v-for="n in 6" :key="n" :value="n">{{ n }} {{ guestLabel(n) }}</option>
      </select>
    </template>
  </GuestAltLayout>
</template>

<script setup lang="ts">
import GuestAltLayout from './GuestAltLayout.vue';
import { useGuestCommit } from './useGuestCommit';

const { setRoomAdults, commit } = useGuestCommit();

function guestLabel(n: number) {
  if (n === 1) return 'гость';
  if (n >= 2 && n <= 4) return 'гостя';
  return 'гостей';
}

function onChange(index: number, event: Event) {
  const n = Number((event.target as HTMLSelectElement).value);
  setRoomAdults(index, n);
  commit();
}
</script>

<style scoped>
.compact-select {
  inline-size: 100%;
  border: none;
  outline: none;
  font-size: 16px;
  font-weight: 500;
  background: transparent;
  color: var(--bench-text, #2d3137);
  cursor: pointer;
}
</style>
