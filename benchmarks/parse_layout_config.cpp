#include "LayoutIO.hpp"
#include "PhysicalRouting.hpp"
#include <iostream>

int main(int argc,char** argv) {
  if (argc!=3) {
    std::cerr<<"usage: parse_layout_config LAYOUT CONFIG\n";
    return 64;
  }
  try {
    Layout layout=readLayoutFile(argv[1]);
    PhysicalConfig config=readPhysicalConfig(argv[2],layout);
    std::cout<<"{"<<"\"accepted\":true,\"layers\":"<<layout.layers
             <<",\"rows\":"<<layout.rows<<",\"cols\":"<<layout.cols
             <<",\"nets\":"<<layout.nets.size()<<",\"terminal_counts\":{";
    for(std::size_t i=0;i<layout.nets.size();++i) {
      if(i) std::cout<<",";
      std::cout<<"\""<<layout.nets[i].name<<"\":"<<layout.nets[i].terminals.size();
    }
    std::cout<<"},\"mode\":\""<<config.mode<<"\"}\n";
    return 0;
  } catch(const std::exception& e) {
    std::cerr<<"ERROR: "<<e.what()<<"\n";
    return 1;
  }
}
