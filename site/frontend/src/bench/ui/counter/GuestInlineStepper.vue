<template>
  <GuestAltLayout class="inline-guests">
    <template #adults="{ room, index }">
      <div class="guests-row">
        <button type="button" class="step-btn" :disabled="room.adults <= 1" @click="dec(index)">−</button>
        <span class="count">{{ room.adults }}</span>
        <button type="button" class="step-btn" :disabled="room.adults >= 6" @click="inc(index)">+</button>
      </div>
    </template>
  </GuestAltLayout>
</template>

<script setup lang="ts">
import GuestAltLayout from './GuestAltLayout.vue';
import { useGuestCommit } from './useGuestCommit';

const { rooms, setRoomAdults, commit } = useGuestCommit();

function inc(index: number) {
  const room = rooms.value[index];
  if (!room || room.adults >= 6) return;
  setRoomAdults(index, room.adults + 1);
  commit();
}

function dec(index: number) {
  const room = rooms.value[index];
  if (!room || room.adults <= 1) return;
  setRoomAdults(index, room.adults - 1);
  commit();
}
</script>

<style scoped>
.guests-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.step-btn {
  inline-size: 28px;
  block-size: 28px;
  border: 1px solid var(--bench-border, #c4c4c4);
  border-radius: 8px;
  background: var(--bench-surface-elevated, #fff);
  color: var(--bench-text, #2d3137);
  font-size: 16px;
  line-height: 1;
  cursor: pointer;
  padding: 0;
}

.step-btn:disabled {
  opacity: 0.4;
  cursor: default;
}

.count {
  font-size: 16px;
  font-weight: 600;
  min-inline-size: 20px;
  text-align: center;
  color: var(--bench-text, #2d3137);
}
</style>
