<template>
  <GuestAltLayout>
    <template #adults="{ room, index }">
      <div class="pillRow">
        <button
          v-for="n in 6"
          :key="n"
          type="button"
          class="pill"
          :class="{ active: room.adults === n }"
          @click="pick(index, n)"
        >
          {{ n }}
        </button>
      </div>
    </template>
  </GuestAltLayout>
</template>

<script setup lang="ts">
import GuestAltLayout from './GuestAltLayout.vue';
import { useGuestCommit } from './useGuestCommit';

const { setRoomAdults, commit } = useGuestCommit();

function pick(index: number, n: number) {
  setRoomAdults(index, n);
  commit();
}
</script>

<style scoped>
.pillRow {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.pill {
  min-inline-size: 32px;
  padding: 6px 10px;
  border-radius: 999px;
  border: 1px solid var(--bench-border, #cbd5e1);
  background: var(--bench-surface-elevated, #fff);
  color: var(--bench-text, #2d3137);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  line-height: 1;
}

.pill.active {
  background: #2563eb;
  border-color: #2563eb;
  color: #fff;
}
</style>
