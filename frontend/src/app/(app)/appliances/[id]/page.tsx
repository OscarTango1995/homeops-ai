import { ApplianceDetailClient } from "@/components/appliances/appliance-detail-client";

export default async function ApplianceDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <ApplianceDetailClient applianceId={id} />;
}
