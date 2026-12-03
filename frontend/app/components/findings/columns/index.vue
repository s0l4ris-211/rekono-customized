<template>
  <FindingsMultiple
    endpoint="/api/columns/"
    entity-name="Column"
    entity-name-plural="Columns"
    icon="i-lucide-columns-3"
    :columns="columns"
    :ordering="['id', 'name', 'data_type']"
    :custom-default-filters="tableProp ? { table: tableProp } : undefined"
    is-asset
    disable-item-link
    :disable-url-sync="disableUrlSync"
    :link-to-original-page="linkToOriginalPage"
  />
</template>

<script setup lang="ts">
const props = defineProps<{
  table?: number;
  disableUrlSync?: boolean;
  linkToOriginalPage?: string;
}>();
const { table: tableProp } = toRefs(props);
const table = useTable();

const columns = computed(() => [
  {
    accessorKey: "name",
    header: "Name",
    icon: "i-lucide-columns-3",
    cell: ({ row }) => table.valueCell(row.getValue("name")),
  },
  {
    accessorKey: "data_type",
    header: "Data type",
    icon: "i-lucide-type",
    cell: ({ row }) => table.valueCell(row.getValue("data_type")),
  },
]);
</script>
