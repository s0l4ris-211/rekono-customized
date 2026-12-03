<template>
  <FindingsSingle
    :loading="loading"
    icon="i-lucide-columns-3"
    :api="api"
    :title="column?.name || ''"
    :finding="column"
    entity-name="Column"
    is-asset
    fix-verb="Discard"
    @update="fetch()"
  >
    <template #metadata>
      <div v-if="column?.data_type" class="flex items-center gap-2 flex-wrap">
        <span class="text-muted">Data type:</span>
        <span class="text-base">{{ column.data_type }}</span>
      </div>
    </template>
  </FindingsSingle>
</template>

<script setup lang="ts">
const api = useApi("/api/columns/");
const route = useRoute();
const column = ref();
const loading = ref(true);

function fetch(initial: boolean = false) {
  loading.value = true;
  (initial ? api.getOrError : api.get)(`${route.params.column_id}/`)
    .then((response) => {
      column.value = response;
    })
    .finally(() => {
      loading.value = false;
    });
}

onMounted(() => fetch(true));
</script>
