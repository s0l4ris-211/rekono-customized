<template>
  <FindingsSingle
    :loading="loading"
    icon="i-lucide-table"
    :api="api"
    :title="tableFinding?.name || ''"
    :finding="tableFinding"
    entity-name="Table"
    is-asset
    fix-verb="Discard"
    @update="fetch()"
  >
    <template #custom>
      <UPageCard
        v-if="tableFinding?.column?.length > 0"
        variant="outline"
        :ui="{ header: 'w-full', container: 'min-w-0' }"
      >
        <FindingsColumns
          :table="tableFinding.id"
          :link-to-original-page="`/projects/${route.params.project_id}/columns?table=${tableFinding.id}`"
          disable-url-sync
        />
      </UPageCard>
    </template>
  </FindingsSingle>
</template>

<script setup lang="ts">
const api = useApi("/api/tables/");
const route = useRoute();
const tableFinding = ref();
const loading = ref(true);

function fetch(initial: boolean = false) {
  loading.value = true;
  (initial ? api.getOrError : api.get)(`${route.params.table_id}/`)
    .then((response) => {
      tableFinding.value = response;
    })
    .finally(() => {
      loading.value = false;
    });
}

onMounted(() => fetch(true));
</script>
