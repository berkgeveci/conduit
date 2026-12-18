// Uses Conduit's three libraries from the llnl-conduit-libs wheel.
#include <conduit.hpp>
#include <conduit_blueprint.hpp>
#include <conduit_relay.hpp>

#include <iostream>

int main()
{
  conduit::Node mesh, info;
  conduit::blueprint::mesh::examples::braid("hexs", 3, 3, 3, mesh);
  if (!conduit::blueprint::mesh::verify(mesh, info))
  {
    std::cerr << info.to_yaml() << std::endl;
    return 1;
  }
  conduit::relay::io::save(mesh, "consumer_mesh.json", "conduit_json");
  conduit::Node back;
  conduit::relay::io::load("consumer_mesh.json", "conduit_json", back);
  conduit::Node diff;
  if (mesh.diff(back, diff))
  {
    std::cerr << diff.to_yaml() << std::endl;
    return 1;
  }
  conduit::Node about;
  conduit::about(about);
  std::cout << "conduit " << about["version"].as_string()
            << ": braid mesh verified and round-tripped through relay (conduit_json)" << std::endl;
  return 0;
}
