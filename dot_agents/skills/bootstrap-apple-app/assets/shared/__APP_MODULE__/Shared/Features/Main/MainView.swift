// By __AUTHOR__

import SwiftUI

struct MainView: View {
  var body: some View {
    ContentUnavailableView {
      Label {
        Text("__APP_NAME__", bundle: #bundle)
      } icon: {
        Image(systemName: "app")
      }
    } description: {
      Text("__APP_SUMMARY__", bundle: #bundle)
    }
    .padding()
  }
}

#Preview {
  MainView()
}
