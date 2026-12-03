<template>
  <div class="space-y-4 mx-auto mt-3">
    <UAlert
      v-if="!table"
      color="warning"
      variant="subtle"
      icon="i-lucide-triangle-alert"
      description="No table selected. Select a table in the Tables section to list its discovered columns"
      class="mb-4"
    />
    <UFormField :required="required" label="Columns" name="columns">
      <USelectMenu
        :model-value="columns"
        multiple
        class="w-full"
        icon="i-lucide-columns-3"
        placeholder="Select the columns to use"
        :items="columnOptions"
        value-key="id"
        label-key="name"
        description-key="data_type"
        :filter-fields="['name', 'data_type']"
        :disabled="!table"
        size="xl"
        @update:model-value="
          (value) => {
            columns = value;
            $emit('update-columns', columns);
          }
        "
      >
        <template #trailing>
          <UIcon
            v-if="columns.length === 0"
            class="group-data-[state=open]:rotate-180 transition-transform duration-200"
            name="i-lucide-chevron-down"
          />
          <UButton
            v-else
            icon="i-lucide-x"
            variant="ghost"
            color="neutral"
            size="sm"
            aria-label="Clear columns"
            @click="columns = []"
          />
        </template>
      </USelectMenu>
    </UFormField>
  </div>
</template>

<script setup lang="ts">
const props = defineProps<{
  api: typeof useApi;
  required: boolean;
  table: number | undefined;
}>();
defineEmits<{
  "update-columns": [newColumns: Array<number>];
}>();

const columns = ref([]);
const columnOptions = ref([]);

function loadColumns() {
  if (!props.table) {
    columnOptions.value = [];
    return;
  }
  props.api
    .list("columns/", { table: props.table }, true)
    .then((response) => {
      columnOptions.value = response.items;
    });
}

watch(
  () => [props.required, props.table],
  () => (props.required && props.table ? loadColumns() : null),
);
</script>
