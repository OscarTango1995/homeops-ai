import { HomeDetailClient } from "@/components/homes/home-detail-client";

export default async function HomeDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <HomeDetailClient homeId={id} />;
}
